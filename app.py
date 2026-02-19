import yt_dlp
from flask import Flask, render_template, request, Response, stream_with_context

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/download', methods=['POST'])
def download():
    video_url = request.form.get('url')
    if not video_url:
        return "URLを入力してください", 400

    ydl_opts = {
        # Railwayの環境制限を考慮し、ffmpeg不要な形式（720p以下）を優先
        'format': 'best[ext=mp4]/best',
        'quiet': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=False)
            video_title = info.get('title', 'video')
            # 実際の動画ファイルのURLを取得
            direct_url = info['url']

            # ファイル名をヘッダーに設定してブラウザにダウンロードさせる
            headers = {
                "Content-Disposition": f"attachment; filename={video_title}.mp4"
            }
            
            # YouTubeのサーバーからデータを読み取ってそのまま転送する（プロキシ方式）
            import requests
            def generate():
                r = requests.get(direct_url, stream=True)
                for chunk in r.iter_content(chunk_size=1024*1024):
                    if chunk:
                        yield chunk

            return Response(stream_with_context(generate()), headers=headers, content_type="video/mp4")

    except Exception as e:
        return f"エラーが発生しました: {str(e)}", 500

if __name__ == '__main__':
    import os
    # Railwayが指定するポート番号を読み取る（デフォルト5000）
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
