from flask import Flask, after_this_request, request, jsonify, send_file, render_template, redirect, Response, stream_with_context
import yt_dlp
import time
import urllib.request
import re
import os
import tempfile

app = Flask(__name__)

@app.route('/')
def hi():
    return render_template('index.html')

@app.route('/stream/audio', methods = ["POST"])
def hu():
    if request.method == 'POST':
        return redirect(f"/stream/audio/{request.form.get('video_id')}")
    return "<h1> stream</h1>"

@app.route('/stream/video', methods = ["POST"])
def huu():
    if request.method == 'POST':
        return redirect(f"/stream/video/{request.form.get('video_id')}")
    return "<h1> stream</h1>"

@app.route('/stream/audio/<video_id>', methods = ["GET"])
def yep(video_id):
    if request.method == 'GET':
        
        ydl_opts = {
            'format': 'bestaudio[ext=m4a]/bestaudio',
            'quiet': True,
            'no_warnings': True,
        }
        youtube_url = f"https://youtube.com/watch?v={video_id}"
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(youtube_url, download=False)
                audio_url = info.get("url")
                # Clean the video title so it is safe to use as a filename
                raw_title = info.get("title", video_id)
                safe_title = re.sub(r'[\\/*?:"<>|]', "", raw_title)

            req = urllib.request.Request(audio_url, headers={"User-Agent": "Mozilla/5.0"})
            upstream = urllib.request.urlopen(req)

            def generate():
                try:
                    while True:
                        chunk = upstream.read(8192)
                        if not chunk:
                            break
                        yield chunk
                finally:
                    upstream.close()

            headers = {
                "Content-Disposition": f'attachment; filename="{safe_title}.m4a"',
                "Content-Type": "audio/mp4"
            }
            if upstream.headers.get("Content-Length"):
                headers["Content-Length"] = upstream.headers.get("Content-Length")

            return Response(stream_with_context(generate()), headers=headers)

        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
        return "<h1> return</h1>"
    
@app.route('/stream/video/<video_id>', methods = ["GET"])
def yaep(video_id):
    if request.method == 'GET':
        
        temp_dir = tempfile.mkdtemp()
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best',
            'merge_output_format': 'mp4',
            'outtmpl': os.path.join(temp_dir, '%(id)s.%(ext)s'),
            'quiet': True,
            'no_warnings': True,
        }
        youtube_url = f"https://youtube.com/watch?v={video_id}"
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(youtube_url, download=True)
                raw_title = info.get("title", video_id)
                safe_title = re.sub(r'[\\/*?:"<>|]', "", raw_title)
                file_path = os.path.join(temp_dir, f"{video_id}.mp4")

            @after_this_request
            def cleanup(response):
                try:
                    if os.path.exists(file_path):
                        os.remove(file_path)
                    os.rmdir(temp_dir)
                except Exception:
                    pass
                return response

            return send_file(
                file_path,
                as_attachment=True,
                download_name=f"{safe_title}.mp4",
                mimetype="video/mp4"
            )
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    
        return "<h1> return</h1>"