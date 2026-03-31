from flask import Flask, render_template, request, send_file, jsonify
import pandas as pd
import numpy as np
import os
from werkzeug.utils import secure_filename
import json
from datetime import datetime

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['HISTORY_FILE'] = 'history.json'

os.makedirs('uploads', exist_ok=True)
os.makedirs('outputs', exist_ok=True)

ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls', 'json', 'xml'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def load_file(filepath):
    extension = filepath.rsplit('.', 1)[1].lower()
    if extension == 'csv':
        return pd.read_csv(filepath)
    elif extension in ['xlsx', 'xls']:
        return pd.read_excel(filepath)
    elif extension == 'json':
        return pd.read_json(filepath)
    elif extension == 'xml':
        return pd.read_xml(filepath)


def standardize_missing_values(df):
    """
    CORRECTION 1 : Standardise toutes les formes de valeurs manquantes
    Remplace --, na, N/A, ?, etc. par NaN
    """
    missing_representations = ['--', 'na', 'n/a', 'N/A', 'NA', 'none', 'None', 'null', 'NULL', '?', '', ' ']
    df = df.replace(missing_representations, np.nan)
    return df


def convert_column_types(df):
    """
    CORRECTION 2 : Convertit les colonnes vers le bon type
    Tente de convertir chaque colonne en numérique si possible
    """
    for col in df.columns:
        try:
            df[col] = pd.to_numeric(df[col], errors='ignore')
        except:
            pass
    return df


def clean_aberrant_text_values(df):
    """
    CORRECTION 3 : Détecte les valeurs textuelles aberrantes dans des colonnes numériques
    Ex: 'HURLEY' dans une colonne de nombre de salles de bain
    """
    for col in df.columns:
        converted = pd.to_numeric(df[col], errors='coerce')
        # Si plus de 50% des valeurs sont convertibles, c'est une colonne numérique
        non_null = df[col].dropna()
        if len(non_null) > 0:
            ratio = converted.notna().sum() / len(non_null)
            if ratio > 0.5:
                df[col] = converted  # Remplace les valeurs non convertibles par NaN
    return df


def clean_aberrant_categorical_values(df):
    """
    CORRECTION 4 : Détecte les valeurs numériques aberrantes dans des colonnes catégorielles
    Ex: '12' dans une colonne OWN_OCCUPIED qui devrait contenir Y/N
    """
    for col in df.select_dtypes(include=['object']).columns:
        value_counts = df[col].value_counts()
        total = len(df[col].dropna())
        for val in value_counts.index:
            # Si une valeur représente moins de 15% et semble aberrante
            try:
                float(val)  # Si la valeur est un nombre dans une colonne texte
                if value_counts[val] / total < 0.15:
                    df[col] = df[col].replace(val, np.nan)
            except (ValueError, TypeError):
                pass
    return df


def analyze_data(df):
    """Analyse les données avant nettoyage"""
    # Standardiser d'abord pour une analyse correcte
    df_temp = standardize_missing_values(df.copy())
    df_temp = convert_column_types(df_temp)
    df_temp = clean_aberrant_text_values(df_temp)

    analysis = {
        'total_lignes': len(df_temp),
        'total_colonnes': len(df_temp.columns),
        'valeurs_manquantes': int(df_temp.isnull().sum().sum()),
        'doublons': int(df_temp.duplicated().sum()),
        'valeurs_aberrantes': 0,
        'colonnes_numeriques': [],
        'colonnes_textuelles': [],
        'details_colonnes': {}
    }

    for col in df_temp.columns:
        col_info = {
            'nom': col,
            'valeurs_manquantes': int(df_temp[col].isnull().sum()),
            'type': str(df_temp[col].dtype)
        }

        if df_temp[col].dtype in ['float64', 'int64']:
            analysis['colonnes_numeriques'].append(col)
            Q1 = df_temp[col].quantile(0.25)
            Q3 = df_temp[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            aberrantes = ((df_temp[col] < lower_bound) | (df_temp[col] > upper_bound)).sum()
            col_info['valeurs_aberrantes'] = int(aberrantes)
            analysis['valeurs_aberrantes'] += int(aberrantes)
        else:
            analysis['colonnes_textuelles'].append(col)

        analysis['details_colonnes'][col] = col_info

    return analysis


def clean_data(df):
    """Nettoie les données avec toutes les corrections"""
    stats = {
        'lignes_avant': len(df),
        'valeurs_manquantes': 0,
        'doublons': 0,
        'valeurs_aberrantes': 0
    }

    # CORRECTION 1 : Standardiser les valeurs manquantes
    df = standardize_missing_values(df)

    # CORRECTION 2 : Convertir les types
    df = convert_column_types(df)

    # CORRECTION 3 : Nettoyer les valeurs textuelles aberrantes dans colonnes numériques
    df = clean_aberrant_text_values(df)

    # CORRECTION 4 : Nettoyer les valeurs numériques aberrantes dans colonnes catégorielles
    df = clean_aberrant_categorical_values(df)

    # Compter les valeurs manquantes après standardisation
    stats['valeurs_manquantes'] = int(df.isnull().sum().sum())

    # 1. Traiter les valeurs manquantes
    for col in df.columns:
        if df[col].dtype in ['float64', 'int64']:
            df[col] = df[col].fillna(df[col].mean())
        else:
            df[col] = df[col].fillna("Unknown")

    # 2. Supprimer les doublons
    stats['doublons'] = int(df.duplicated().sum())
    df.drop_duplicates(inplace=True)

    # 3. Traiter les valeurs aberrantes (IQR)
    for col in df.select_dtypes(include=['float64', 'int64']).columns:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR

        aberrantes = ((df[col] < lower_bound) | (df[col] > upper_bound)).sum()
        stats['valeurs_aberrantes'] += int(aberrantes)

        median = df[col].median()
        df[col] = df[col].apply(lambda x: median if x < lower_bound or x > upper_bound else x)

    # 4. Normalisation Min-Max
    for col in df.select_dtypes(include=['float64', 'int64']).columns:
        min_val = df[col].min()
        max_val = df[col].max()
        if max_val - min_val != 0:
            df[col] = (df[col] - min_val) / (max_val - min_val)

    stats['lignes_apres'] = len(df)
    return df, stats


def save_to_history(filename, output_filename, stats):
    try:
        with open(app.config['HISTORY_FILE'], 'r', encoding='utf-8') as f:
            history = json.load(f)
    except:
        history = []

    entry = {
        'id': len(history) + 1,
        'fichier_original': filename,
        'fichier_nettoye': output_filename,
        'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'lignes_avant': stats['lignes_avant'],
        'lignes_apres': stats['lignes_apres'],
        'valeurs_manquantes_corrigees': stats['valeurs_manquantes'],
        'doublons_supprimes': stats['doublons'],
        'valeurs_aberrantes_corrigees': stats['valeurs_aberrantes']
    }

    history.append(entry)

    with open(app.config['HISTORY_FILE'], 'w', encoding='utf-8') as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze_file():
    if 'file' not in request.files:
        return jsonify({'error': 'Aucun fichier sélectionné'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'Aucun fichier sélectionné'}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'temp_' + filename)
        file.save(filepath)

        try:
            df = load_file(filepath)
            analysis = analyze_data(df)
            os.remove(filepath)
            return jsonify(analysis)
        except Exception as e:
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({'error': str(e)}), 500

    return jsonify({'error': 'Type de fichier non autorisé'}), 400


@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return 'Aucun fichier sélectionné', 400

    file = request.files['file']

    if file.filename == '':
        return 'Aucun fichier sélectionné', 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        try:
            df = load_file(filepath)
            df_cleaned, stats = clean_data(df)

            output_filename = 'cleaned_' + filename.rsplit('.', 1)[0] + '.csv'
            output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
            df_cleaned.to_csv(output_path, index=False)

            save_to_history(filename, output_filename, stats)

            return send_file(output_path, as_attachment=True)
        except Exception as e:
            return f'Erreur lors du traitement: {str(e)}', 500

    return 'Type de fichier non autorisé', 400


@app.route('/historique')
def get_history():
    try:
        with open(app.config['HISTORY_FILE'], 'r', encoding='utf-8') as f:
            history = json.load(f)
        return jsonify(history)
    except:
        return jsonify([])


@app.route('/download/<filename>')
def download_file(filename):
    filepath = os.path.join(app.config['OUTPUT_FOLDER'], filename)
    if os.path.exists(filepath):
        return send_file(filepath, as_attachment=True)
    return 'Fichier non trouvé', 404


if __name__ == '__main__':
    app.run(debug=True)