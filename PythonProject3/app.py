from flask import Flask, render_template, request, send_file, jsonify
import os
from werkzeug.utils import secure_filename
from data_processor import DataProcessor
import traceback

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
app.config['ALLOWED_EXTENSIONS'] = {'csv', 'xlsx', 'xls', 'json', 'xml'}

# Créer les dossiers nécessaires
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'Aucun fichier fourni'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'Aucun fichier sélectionné'}), 400

        if not allowed_file(file.filename):
            return jsonify({'error': 'Format de fichier non supporté'}), 400

        # Options de traitement
        options = {
            'handle_missing': request.form.get('handle_missing', 'drop'),
            'handle_outliers': request.form.get('handle_outliers', 'keep'),
            'handle_duplicates': request.form.get('handle_duplicates', 'drop'),
            'normalize': request.form.get('normalize', 'standard'),
            'outlier_method': request.form.get('outlier_method', 'iqr'),
            'missing_strategy': request.form.get('missing_strategy', 'mean')
        }

        # Sauvegarder le fichier
        filename = secure_filename(file.filename)
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(input_path)

        # Traiter les données
        processor = DataProcessor(input_path, options)
        report = processor.process()

        # Sauvegarder le fichier nettoyé
        output_filename = f"cleaned_{filename.rsplit('.', 1)[0]}.csv"
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
        processor.save(output_path)

        return jsonify({
            'success': True,
            'report': report,
            'download_url': f'/download/{output_filename}'
        })

    except Exception as e:
        print(traceback.format_exc())
        return jsonify({'error': f'Erreur lors du traitement: {str(e)}'}), 500


@app.route('/download/<filename>')
def download_file(filename):
    try:
        file_path = os.path.join(app.config['OUTPUT_FOLDER'], filename)
        return send_file(file_path, as_attachment=True, download_name=filename)
    except Exception as e:
        return jsonify({'error': f'Fichier introuvable: {str(e)}'}), 404


if __name__ == '__main__':
    app.run(debug=True, port=5000)


