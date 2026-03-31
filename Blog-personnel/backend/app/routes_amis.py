from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Utilisateur, DemandeAmi

amis_bp = Blueprint('amis', __name__)

# Rechercher un utilisateur
@amis_bp.route('/utilisateurs/recherche', methods=['GET'])
@jwt_required()
def rechercher_utilisateur():
    username = request.args.get('username')
    utilisateurs = Utilisateur.query.filter(
        Utilisateur.username.like(f'%{username}%')
    ).all()
    return jsonify([{
        'id': u.id,
        'username': u.username,
        'nom_complet': u.nom_complet
    } for u in utilisateurs]), 200

# Envoyer une demande d'ami
@amis_bp.route('/amis/demande', methods=['POST'])
@jwt_required()
def envoyer_demande():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    receveur_id = data.get('receveur_id')

    if user_id == receveur_id:
        return jsonify({'message': 'Vous ne pouvez pas vous ajouter vous-même'}), 400

    demande_existante = DemandeAmi.query.filter_by(
        demandeur_id=user_id,
        receveur_id=receveur_id
    ).first()

    if demande_existante:
        return jsonify({'message': 'Demande déjà envoyée'}), 400

    demande = DemandeAmi(demandeur_id=user_id, receveur_id=receveur_id)
    db.session.add(demande)
    db.session.commit()
    return jsonify({'message': 'Demande envoyée avec succès'}), 201

# Voir les demandes reçues
@amis_bp.route('/amis/demandes', methods=['GET'])
@jwt_required()
def voir_demandes():
    user_id = int(get_jwt_identity())
    demandes = DemandeAmi.query.filter_by(
        receveur_id=user_id,
        statut='en_attente'
    ).all()

    return jsonify([{
        'id': d.id,
        'demandeur_id': d.demandeur_id
    } for d in demandes]), 200

# Accepter une demande d'ami
@amis_bp.route('/amis/accepter/<int:demande_id>', methods=['PUT'])
@jwt_required()
def accepter_demande(demande_id):
    user_id = int(get_jwt_identity())
    demande = DemandeAmi.query.filter_by(
        id=demande_id,
        receveur_id=user_id
    ).first()

    if not demande:
        return jsonify({'message': 'Demande non trouvée'}), 404

    demande.statut = 'accepte'
    db.session.commit()
    return jsonify({'message': 'Demande acceptée'}), 200

# Supprimer un ami
@amis_bp.route('/amis/<int:ami_id>', methods=['DELETE'])
@jwt_required()
def supprimer_ami(ami_id):
    user_id = int(get_jwt_identity())
    demande = DemandeAmi.query.filter(
        ((DemandeAmi.demandeur_id == user_id) & (DemandeAmi.receveur_id == ami_id)) |
        ((DemandeAmi.demandeur_id == ami_id) & (DemandeAmi.receveur_id == user_id))
    ).first()

    if not demande:
        return jsonify({'message': 'Ami non trouvé'}), 404

    db.session.delete(demande)
    db.session.commit()
    return jsonify({'message': 'Ami supprimé'}), 200
# Bloquer un utilisateur
@amis_bp.route('/amis/bloquer/<int:user_id>', methods=['POST'])
@jwt_required()
def bloquer_utilisateur(user_id):
    bloqueur_id = int(get_jwt_identity())

    # Supprimer la relation d'ami si elle existe
    demande = DemandeAmi.query.filter(
        ((DemandeAmi.demandeur_id == bloqueur_id) & (DemandeAmi.receveur_id == user_id)) |
        ((DemandeAmi.demandeur_id == user_id) & (DemandeAmi.receveur_id == bloqueur_id))
    ).first()

    if demande:
        db.session.delete(demande)

    db.session.commit()
    return jsonify({'message': 'Utilisateur bloqué'}), 200