from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token
from app import db
from app.models import Utilisateur

auth_bp = Blueprint('auth', __name__)


# Inscription
@auth_bp.route('/inscription', methods=['POST'])
def inscription():
    data = request.get_json()

    nom_complet = data.get('nom_complet')
    username = data.get('username')
    mot_de_passe = data.get('mot_de_passe')

    if not nom_complet or not username or not mot_de_passe:
        return jsonify({'message': 'Tous les champs sont obligatoires'}), 400

    if Utilisateur.query.filter_by(username=username).first():
        return jsonify({'message': 'Ce username existe déjà'}), 400

    hashed_password = generate_password_hash(mot_de_passe)
    nouvel_utilisateur = Utilisateur(
        nom_complet=nom_complet,
        username=username,
        mot_de_passe=hashed_password
    )

    db.session.add(nouvel_utilisateur)
    db.session.commit()

    return jsonify({'message': 'Inscription réussie'}), 201


# Connexion
@auth_bp.route('/connexion', methods=['POST'])
def connexion():
    data = request.get_json()

    username = data.get('username')
    mot_de_passe = data.get('mot_de_passe')

    utilisateur = Utilisateur.query.filter_by(username=username).first()

    if not utilisateur or not check_password_hash(utilisateur.mot_de_passe, mot_de_passe):
        return jsonify({'message': 'Username ou mot de passe incorrect'}), 401

    access_token = create_access_token(identity=str(utilisateur.id))

    return jsonify({
        'access_token': access_token,
        'user_id': utilisateur.id,
        'username': utilisateur.username,
        'nom_complet': utilisateur.nom_complet
    }), 200