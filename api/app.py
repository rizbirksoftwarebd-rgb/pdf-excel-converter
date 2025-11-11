from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import uuid
from pdf_processor import PDFProcessor

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'temp_files'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

pdf_processor = PDFProcessor()


@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "API Ready", "service": "PDF-to-Excel-API"})


@app.route('/api/convert', methods=['POST'])
def convert_pdf_to_excel():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    if not file.filename.lower().endswith('.pdf'):
        return jsonify({"error": "File must be a PDF"}), 400

    try:
        # Save uploaded file
        file_id = str(uuid.uuid4())[:8]
        input_filename = f"{file_id}_{file.filename}"
        input_path = os.path.join(UPLOAD_FOLDER, input_filename)
        file.save(input_path)

        # Process PDF
        result = pdf_processor.process_pdf(input_path, file.filename, UPLOAD_FOLDER)

        # Clean up input file
        if os.path.exists(input_path):
            os.remove(input_path)

        if result['success']:
            return jsonify({
                "success": True,
                "message": "PDF converted successfully",
                "download_url": f"/api/download/{result['filename']}",
                "filename": result['filename'],
                "file_size": result['file_size'],
                "pages_processed": result['pages_processed']
            })
        else:
            return jsonify({"error": result['message']}), 400

    except Exception as e:
        return jsonify({"error": f"Processing failed: {str(e)}"}), 500


@app.route('/api/download/<filename>', methods=['GET'])
def download_file(filename):
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True, download_name=filename)
    return jsonify({"error": "File not found"}), 404


# Future API endpoints
@app.route('/api/batch/convert', methods=['POST'])
def batch_convert():
    return jsonify({"message": "Batch conversion endpoint", "status": "coming_soon"})


@app.route('/api/files/cleanup', methods=['POST'])
def cleanup_files():
    import glob
    files = glob.glob(os.path.join(UPLOAD_FOLDER, "*"))
    for f in files:
        os.remove(f)
    return jsonify({"message": f"Cleaned {len(files)} files"})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)