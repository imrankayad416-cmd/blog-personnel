from app.models import Article, Utilisateur, DemandeAmi
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Article, Utilisateur

articles_bp = Blueprint('articles', __name__)

# Créer un article
@articles_bp.route('/articles', methods=['POST'])
@jwt_required()
def creer_article():
    user_id = get_jwt_identity()
    data = request.get_json()

    titre = data.get('titre')
    contenu = data.get('contenu')
    est_public = data.get('est_public', True)
    commentaires_actives = data.get('commentaires_actives', True)

    if not titre or not contenu:
        return jsonify({'message': 'Titre et contenu obligatoires'}), 400

    article = Article(
        titre=titre,
        contenu=contenu,
        est_public=est_public,
        commentaires_actives=commentaires_actives,
        utilisateur_id=user_id
    )

    db.session.add(article)
    db.session.commit()

    return jsonify({'message': 'Article créé avec succès'}), 201

# Voir ses propres articles
@articles_bp.route('/articles', methods=['GET'])
@jwt_required()
def mes_articles():
    user_id = get_jwt_identity()
    articles = Article.query.filter_by(utilisateur_id=user_id).all()

    return jsonify([{
        'id': a.id,
        'titre': a.titre,
        'contenu': a.contenu,
        'est_public': a.est_public,
        'commentaires_actives': a.commentaires_actives,
        'date_creation': a.date_creation.strftime('%Y-%m-%d %H:%M')
    } for a in articles]), 200

# Modifier un article
@articles_bp.route('/articles/<int:article_id>', methods=['PUT'])
@jwt_required()
def modifier_article(article_id):
    user_id = get_jwt_identity()
    article = Article.query.filter_by(id=article_id, utilisateur_id=user_id).first()

    if not article:
        return jsonify({'message': 'Article non trouvé'}), 404

    data = request.get_json()
    article.titre = data.get('titre', article.titre)
    article.contenu = data.get('contenu', article.contenu)
    article.est_public = data.get('est_public', article.est_public)
    article.commentaires_actives = data.get('commentaires_actives', article.commentaires_actives)

    db.session.commit()
    return jsonify({'message': 'Article modifié avec succès'}), 200

# Supprimer un article
@articles_bp.route('/articles/<int:article_id>', methods=['DELETE'])
@jwt_required()
def supprimer_article(article_id):
    user_id = get_jwt_identity()
    article = Article.query.filter_by(id=article_id, utilisateur_id=user_id).first()

    if not article:
        return jsonify({'message': 'Article non trouvé'}), 404

    db.session.delete(article)
    db.session.commit()
    return jsonify({'message': 'Article supprimé avec succès'}), 200


# Voir les articles des amis
@articles_bp.route('/articles/amis', methods=['GET'])
@jwt_required()
def articles_amis():
    user_id = int(get_jwt_identity())

    # Récupérer les amis acceptés
    amis = DemandeAmi.query.filter(
        ((DemandeAmi.demandeur_id == user_id) | (DemandeAmi.receveur_id == user_id)),
        DemandeAmi.statut == 'accepte'
    ).all()

    amis_ids = []
    for a in amis:
        if a.demandeur_id == user_id:
            amis_ids.append(a.receveur_id)
        else:
            amis_ids.append(a.demandeur_id)

    articles = Article.query.filter(
        Article.utilisateur_id.in_(amis_ids),
        Article.est_public == True
    ).all()

    return jsonify([{
        'id': a.id,
        'titre': a.titre,
        'contenu': a.contenu,
        'date_creation': a.date_creation.strftime('%Y-%m-%d %H:%M'),
        'auteur_id': a.utilisateur_id
    } for a in articles]), 200