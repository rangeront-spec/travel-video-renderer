import os
import sys
import uuid
from flask import Flask, request, send_file, jsonify
from moviepy.editor import VideoFileClip, AudioFileClip, TextClip, CompositeVideoClip

app = Flask(__name__)
application = app
UPLOAD_FOLDER = "/tmp"

@app.route('/render-reel', methods=['POST'])
def render_reel():
    try:
        session_id = str(uuid.uuid4())
        video_file = request.files.get('video')
        audio_file = request.files.get('audio')
        text_content = request.form.get('text', 'Tanie Loty!')

        if not video_file or not audio_file:
            return jsonify({"error": "Missing video or audio files"}), 400

        in_video = os.path.join(UPLOAD_FOLDER, f"{session_id}_v.mp4")
        in_audio = os.path.join(UPLOAD_FOLDER, f"{session_id}_a.mp3")
        out_video = os.path.join(UPLOAD_FOLDER, f"{session_id}_out.mp4")

        video_file.save(in_video)
        audio_file.save(in_audio)

        video_clip = VideoFileClip(in_video)
        audio_clip = AudioFileClip(in_audio)

        video_clip = video_clip.set_duration(audio_clip.duration)
        video_with_audio = video_clip.set_audio(audio_clip)

        txt_clip = TextClip(text_content, fontsize=32, color='white', font='Arial', method='caption', size=(video_clip.w - 80, None))
        txt_clip = txt_clip.set_position('center').set_duration(audio_clip.duration)

        final_video = CompositeVideoClip([video_with_audio, txt_clip])
        final_video.write_videofile(out_video, codec="libx264", audio_codec="aac", fps=24, logger=None)

        video_clip.close()
        audio_clip.close()
        final_video.close()
        
        os.remove(in_video)
        os.remove(in_audio)

        return send_file(out_video, mimetype="video/mp4", as_attachment=True)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
