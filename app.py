from flask import Flask, render_template, request, redirect, url_for, jsonify
import os
import uuid
from analysis.video_processor import process_video
from analysis.pose_analysis import generate_feedback

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max

ALLOWED_EXTENSIONS = {'mp4', 'mov', 'avi', 'mkv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    if 'video' not in request.files:
        return redirect(url_for('index'))

    file = request.files['video']
    shot_type = request.form.get('shot_type', 'serve')

    if file.filename == '' or not allowed_file(file.filename):
        return redirect(url_for('index'))

    # Save with unique filename
    ext = file.filename.rsplit('.', 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
    file.save(filepath)

    # Run analysis
    metrics = process_video(filepath, shot_type)
    feedback = generate_feedback(metrics, shot_type)

    # Clean up uploaded file after analysis
    os.remove(filepath)

    return render_template('results.html', metrics=metrics, feedback=feedback, shot_type=shot_type)


if __name__ == '__main__':
    os.makedirs('uploads', exist_ok=True)
    app.run(debug=True)
