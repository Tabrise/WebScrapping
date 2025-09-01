from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from scraper import BlogDuModerateurScraper
from datetime import datetime
import json

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    """Page d'accueil avec le formulaire de recherche"""
    return render_template('index.html')

@app.route('/api/search', methods=['POST'])
def search_articles():
    """API pour rechercher les articles selon différents critères"""
    try:
        data = request.get_json()
        
        # Récupération des paramètres de recherche
        date_debut = data.get('date_debut')
        date_fin = data.get('date_fin')
        auteur = data.get('auteur')
        categorie = data.get('categorie')
        sous_categorie = data.get('sous_categorie')
        titre_recherche = data.get('titre_recherche')
        
        # Connexion à MongoDB
        scraper = BlogDuModerateurScraper()
        
        # Construction de la requête MongoDB
        query = {}
        
        if date_debut and date_fin:
            query['date_publication'] = {
                '$gte': date_debut,
                '$lte': date_fin
            }
        elif date_debut:
            query['date_publication'] = {'$gte': date_debut}
        elif date_fin:
            query['date_publication'] = {'$lte': date_fin}
        
        if auteur:
            query['auteur'] = {'$regex': auteur, '$options': 'i'}
        
        if categorie:
            query['categorie'] = {'$regex': categorie, '$options': 'i'}
        
        if sous_categorie:
            query['sous_categorie'] = {'$regex': sous_categorie, '$options': 'i'}
        
        if titre_recherche:
            query['titre'] = {'$regex': titre_recherche, '$options': 'i'}
        
        # Exécution de la requête
        articles = list(scraper.collection.find(query, {'_id': 0}))
        
        # Tri par date de publication (plus récent en premier)
        articles.sort(key=lambda x: x.get('date_publication', ''), reverse=True)
        
        scraper.close()
        
        return jsonify({
            'success': True,
            'count': len(articles),
            'articles': articles
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/article-details', methods=['POST'])
def get_article_details():
    """API pour récupérer les détails complets d'un article"""
    try:
        data = request.get_json()
        article_url = data.get('url')
        
        if not article_url:
            return jsonify({
                'success': False,
                'error': 'URL de l\'article manquante'
            }), 400
        
        # Connexion à MongoDB
        scraper = BlogDuModerateurScraper()
        
        # Rechercher l'article par URL
        article = scraper.collection.find_one({'url': article_url}, {'_id': 0})
        
        scraper.close()
        
        if article:
            return jsonify({
                'success': True,
                'article': article
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Article non trouvé'
            }), 404
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/categories')
def get_categories():
    """API pour récupérer toutes les catégories disponibles"""
    try:
        scraper = BlogDuModerateurScraper()
        
        # Récupération des catégories uniques
        categories = scraper.collection.distinct('categorie')
        sous_categories = scraper.collection.distinct('sous_categorie')
        auteurs = scraper.collection.distinct('auteur')
        
        scraper.close()
        
        return jsonify({
            'success': True,
            'categories': sorted(categories),
            'sous_categories': sorted(sous_categories),
            'auteurs': sorted(auteurs)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/stats')
def get_stats():
    """API pour récupérer les statistiques de la base de données"""
    try:
        scraper = BlogDuModerateurScraper()
        
        # Statistiques générales
        total_articles = scraper.collection.count_documents({})
        categories_count = len(scraper.collection.distinct('categorie'))
        auteurs_count = len(scraper.collection.distinct('auteur'))
        
        # Articles par catégorie
        pipeline = [
            {'$group': {'_id': '$categorie', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}}
        ]
        articles_par_categorie = list(scraper.collection.aggregate(pipeline))
        
        # Articles par mois
        pipeline = [
            {'$group': {'_id': {'$substr': ['$date_publication', 0, 7]}, 'count': {'$sum': 1}}},
            {'$sort': {'_id': -1}}
        ]
        articles_par_mois = list(scraper.collection.aggregate(pipeline))
        
        scraper.close()
        
        return jsonify({
            'success': True,
            'total_articles': total_articles,
            'categories_count': categories_count,
            'auteurs_count': auteurs_count,
            'articles_par_categorie': articles_par_categorie,
            'articles_par_mois': articles_par_mois
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
