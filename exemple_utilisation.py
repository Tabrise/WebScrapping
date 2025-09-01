# Exemple d'utilisation rapide du Scraper Blog du Modérateur

# 1. Scraping d'articles
from scraper import BlogDuModerateurScraper

# Créer une instance du scraper
scraper = BlogDuModerateurScraper()

# Scraper 5 articles de la page d'accueil
print("🔄 Scraping de 5 articles...")
articles = scraper.scrape_articles(max_articles=5)

# Afficher les résultats
for i, article in enumerate(articles, 1):
    print(f"\n{i}. {article['titre']}")
    print(f"   Auteur: {article['auteur']}")
    print(f"   Date: {article['date_publication']}")
    print(f"   Catégorie: {article['categorie']}")

# Fermer la connexion
scraper.close()

# 2. Récupération par catégorie
from get_articles import get_articles_by_category

# Récupérer tous les articles de la catégorie "Marketing"
print("\n🔍 Recherche d'articles par catégorie...")
marketing_articles = get_articles_by_category(category="Marketing")

if marketing_articles:
    print(f"Trouvé {len(marketing_articles)} articles de marketing")
    for article in marketing_articles[:3]:  # Afficher les 3 premiers
        print(f"- {article['titre']}")

# 3. Recherche avancée avec MongoDB
scraper = BlogDuModerateurScraper()

# Articles récents (derniers 30 jours)
from datetime import datetime, timedelta
date_limite = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

articles_recents = list(scraper.collection.find({
    'date_publication': {'$gte': date_limite}
}).sort('date_publication', -1))

print(f"\n📅 Articles récents (30 derniers jours): {len(articles_recents)}")

# Articles d'un auteur spécifique
auteur_articles = list(scraper.collection.find({
    'auteur': {'$regex': 'Marketing', '$options': 'i'}
}))

print(f"👤 Articles contenant 'Marketing' dans l'auteur: {len(auteur_articles)}")

scraper.close()

print("\n✅ Exemple terminé !")
print("💡 Pour lancer l'interface web: python app.py")
