from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
import os

from rag_engine import ingest_docs, ask_question

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/ingest', methods=['POST'])
def ingest_route():
    if 'files' not in request.files:
        return jsonify({"error": "No files part"}), 400
    
    files = request.files.getlist('files') 
    saved_paths = []

    for file in files:
        if file.filename == '':
            continue
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)
        saved_paths.append(file_path)
    
    if not saved_paths:
        return jsonify({"error": "No valid files uploaded"}), 400

    try:
        
        msg = ingest_docs(saved_paths)
        return jsonify({"message": msg})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/query', methods=['POST'])
def query_route():
    data = request.json
    query_text = data.get("query")
    
    try:
        response = ask_question(query_text)
        return jsonify(response)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
  
    app.run(host='0.0.0.0', port=5000, debug=False)