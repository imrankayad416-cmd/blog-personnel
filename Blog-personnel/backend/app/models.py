from app import db
from datetime import datetime

# Table des amis (relation entre utilisateurs)
amis = db.Table('amis',
    db.Column('demandeur_id', db.Integer, db.ForeignKey('utilisateur.id')),
    db.Column('receveur_id', db.Integer, db.ForeignKey('utilisateur.id'))
)

# Table des blocages
bloques = db.Table('bloques',
    db.Column('bloqueur_id', db.Integer, db.ForeignKey('utilisateur.id')),
    db.Column('bloque_id', db.Integer, db.ForeignKey('utilisateur.id'))
)

class Utilisateur(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nom_complet = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    mot_de_passe = db.Column(db.String(200), nullable=False)
    articles = db.relationship('Article', backref='auteur', lazy=True)

class Article(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    contenu = db.Column(db.Text, nullable=False)
    est_public = db.Column(db.Boolean, default=True)
    commentaires_actives = db.Column(db.Boolean, default=True)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey('utilisateur.id'), nullable=False)

class Commentaire(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    contenu = db.Column(db.Text, nullable=False)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey('utilisateur.id'), nullable=False)
    article_id = db.Column(db.Integer, db.ForeignKey('article.id'), nullable=False)

class DemandeAmi(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    demandeur_id = db.Column(db.Integer, db.ForeignKey('utilisateur.id'), nullable=False)
    receveur_id = db.Column(db.Integer, db.ForeignKey('utilisateur.id'), nullable=False)
    statut = db.Column(db.String(20), default='en_attente')