import os
import tempfile
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename

# Import our core logic
from core.parser import parse_resume
from core.scorer import score_resume

app = Flask(__name__)

# Configure upload settings
UPLOAD_FOLDER = tempfile.gettempdir()
ALLOWED_EXTENSIONS = {'pdf'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze():
    # Check if a file is present
    if 'resume' not in request.files:
        return jsonify({'error': 'No resume file provided'}), 400
    
    file = request.files['resume']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if not file or not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Please upload a PDF.'}), 400

    job_description = request.form.get('job_description', '')
    if not job_description.strip():
        return jsonify({'error': 'No job description provided'}), 400

    # Save file temporarily
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    try:
        # Step 1: Parse the resume
        parsed_data = parse_resume(filepath)
        
        # Step 2: Score against job description
        score_data = score_resume(parsed_data, job_description)

        # Clean up the file
        if os.path.exists(filepath):
            os.remove(filepath)

        return jsonify({
            'success': True,
            'parsed_data': parsed_data,
            'score_data': score_data
        })
    except Exception as e:
        # Ensure cleanup
        if os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Debug mode is true for local testing
    app.run(debug=True, port=5000)
