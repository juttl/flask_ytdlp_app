from flask import Flask, render_template, request, send_file, redirect, url_for, flash
from yt_dlp import YoutubeDL
import os
import tempfile

app = Flask(__name__)
# Use environment variable for secret key (safer for deployment)
app.secret_key = os.environ.get("SECRET_KEY", "default_secret")

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        url = request.form.get('url')
        choice = request.form.get('choice')

        if not url:
            flash('Please enter a YouTube URL.')
            return redirect(url_for('index'))

        # Create a temporary directory to save the download
        temp_dir = tempfile.mkdtemp()

        ydl_opts = {
            'outtmpl': os.path.join(temp_dir, '%(title)s.%(ext)s'),
            'quiet': True,
            'no_warnings': True,
        }

        if choice == 'audio':
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        else:
            ydl_opts.update({
                'format': 'bestvideo+bestaudio/best',
                'merge_output_format': 'mp4',
            })

        try:
            with YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
                if choice == 'audio':
                    filename = os.path.splitext(filename)[0] + '.mp3'
            return send_file(filename, as_attachment=True)
        except Exception as e:
            flash(f'Download error: {str(e)}. Note: Some videos may require login or are restricted.')
            return redirect(url_for('index'))

    return render_template('index.html')

if __name__ == "__main__":
    app.run(debug=True)
