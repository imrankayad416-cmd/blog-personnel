import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler
import xml.etree.ElementTree as ET


class DataProcessor:
    def __init__(self, file_path, options):
        self.file_path = file_path
        self.options = options
        self.df = None
        self.report = {
            'original_shape': None,
            'final_shape': None,
            'missing_values': {},
            'outliers': {},
            'duplicates': 0,
            'normalized_columns': []
        }
        self.load_data()

    def load_data(self):
        """Charger les données selon le format"""
        file_ext = self.file_path.rsplit('.', 1)[1].lower()

        if file_ext == 'csv':
            self.df = pd.read_csv(self.file_path)
        elif file_ext in ['xlsx', 'xls']:
            self.df = pd.read_excel(self.file_path)
        elif file_ext == 'json':
            self.df = pd.read_json(self.file_path)
        elif file_ext == 'xml':
            self.df = self.read_xml(self.file_path)
        else:
            raise ValueError(f"Format de fichier non supporté: {file_ext}")

        self.report['original_shape'] = self.df.shape

    def read_xml(self, file_path):
        """Lire un fichier XML et le convertir en DataFrame"""
        tree = ET.parse(file_path)
        root = tree.getroot()

        data = []
        for child in root:
            row = {}
            for elem in child:
                row[elem.tag] = elem.text
            data.append(row)

        return pd.DataFrame(data)

    def handle_missing_values(self):
        """Traiter les valeurs manquantes"""
        missing_count = self.df.isnull().sum()
        self.report['missing_values'] = missing_count[missing_count > 0].to_dict()

        strategy = self.options.get('handle_missing', 'drop')

        if strategy == 'drop':
            self.df = self.df.dropna()
        elif strategy == 'fill':
            # Imputation selon le type de colonne
            for col in self.df.columns:
                if self.df[col].isnull().any():
                    if self.df[col].dtype in ['int64', 'float64']:
                        # Pour les colonnes numériques
                        fill_method = self.options.get('missing_strategy', 'mean')
                        if fill_method == 'mean':
                            self.df[col].fillna(self.df[col].mean(), inplace=True)
                        elif fill_method == 'median':
                            self.df[col].fillna(self.df[col].median(), inplace=True)
                        elif fill_method == 'mode':
                            self.df[col].fillna(self.df[col].mode()[0], inplace=True)
                    else:
                        # Pour les colonnes catégorielles
                        self.df[col].fillna(self.df[col].mode()[0] if not self.df[col].mode().empty else 'Unknown',
                                            inplace=True)

    def handle_outliers(self):
        """Détecter et traiter les valeurs aberrantes"""
        method = self.options.get('outlier_method', 'iqr')
        action = self.options.get('handle_outliers', 'keep')

        numeric_cols = self.df.select_dtypes(include=[np.number]).columns

        for col in numeric_cols:
            if method == 'iqr':
                Q1 = self.df[col].quantile(0.25)
                Q3 = self.df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR

                outliers = ((self.df[col] < lower_bound) | (self.df[col] > upper_bound)).sum()

                if outliers > 0:
                    self.report['outliers'][col] = int(outliers)

                    if action == 'remove':
                        self.df = self.df[(self.df[col] >= lower_bound) & (self.df[col] <= upper_bound)]
                    elif action == 'cap':
                        self.df[col] = self.df[col].clip(lower_bound, upper_bound)

            elif method == 'zscore':
                z_scores = np.abs((self.df[col] - self.df[col].mean()) / self.df[col].std())
                outliers = (z_scores > 3).sum()

                if outliers > 0:
                    self.report['outliers'][col] = int(outliers)

                    if action == 'remove':
                        self.df = self.df[z_scores <= 3]

    def handle_duplicates(self):
        """Traiter les lignes dupliquées"""
        duplicates = self.df.duplicated().sum()
        self.report['duplicates'] = int(duplicates)

        if self.options.get('handle_duplicates', 'drop') == 'drop' and duplicates > 0:
            self.df = self.df.drop_duplicates()

    def normalize_data(self):
        """Normaliser les données numériques"""
        normalize_method = self.options.get('normalize', 'none')

        if normalize_method == 'none':
            return

        numeric_cols = self.df.select_dtypes(include=[np.number]).columns

        if len(numeric_cols) > 0:
            if normalize_method == 'standard':
                scaler = StandardScaler()
                self.df[numeric_cols] = scaler.fit_transform(self.df[numeric_cols])
            elif normalize_method == 'minmax':
                scaler = MinMaxScaler()
                self.df[numeric_cols] = scaler.fit_transform(self.df[numeric_cols])

            self.report['normalized_columns'] = list(numeric_cols)

    def process(self):
        """Exécuter toutes les étapes de traitement"""
        self.handle_missing_values()
        self.handle_outliers()
        self.handle_duplicates()
        self.normalize_data()

        self.report['final_shape'] = self.df.shape
        return self.report

    def save(self, output_path):
        """Sauvegarder le DataFrame nettoyé"""
        self.df.to_csv(output_path, index=False)

    def get_dataframe(self):
        """Retourner le DataFrame traité"""
        return self.df