from scraper import BlogDuModerateurScraper
import json
from datetime import datetime
import argparse

def get_articles_by_category(category=None, sous_category=None, output_file=None):
    """
    Récupère tous les articles d'une catégorie ou sous-catégorie
    et les sauvegarde dans un fichier JSON
    """
    scraper = BlogDuModerateurScraper()
    
    try:
        # Récupération des articles
        articles = scraper.get_articles_by_category(category=category, sous_category=sous_category)
        
        if not articles:
            print("Aucun article trouvé pour les critères spécifiés.")
            return
        
        print(f"Récupération de {len(articles)} articles")
        
        # Affichage des résultats
        for i, article in enumerate(articles, 1):
            print(f"\n{i}. {article['titre']}")
            print(f"   Auteur: {article['auteur']}")
            print(f"   Date: {article['date_publication']}")
            print(f"   Catégorie: {article['categorie']}")
            print(f"   Sous-catégorie: {article['sous_categorie']}")
            print(f"   URL: {article['url']}")
        
        # Sauvegarde dans un fichier JSON
        if output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{output_file}_{timestamp}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(articles, f, ensure_ascii=False, indent=2)
            
            print(f"\nArticles sauvegardés dans: {filename}")
        
        return articles
        
    except Exception as e:
        print(f"Erreur lors de la récupération des articles: {e}")
        return None
    
    finally:
        scraper.close()

def main():
    parser = argparse.ArgumentParser(description='Récupérer les articles par catégorie')
    parser.add_argument('--category', '-c', help='Catégorie à rechercher')
    parser.add_argument('--sous-category', '-s', help='Sous-catégorie à rechercher')
    parser.add_argument('--output', '-o', help='Fichier de sortie (sans extension)')
    
    args = parser.parse_args()
    
    if not args.category and not args.sous_category:
        print("Veuillez spécifier au moins une catégorie ou sous-catégorie")
        print("Exemple: python get_articles.py --category 'Marketing'")
        print("Exemple: python get_articles.py --sous-category 'Réseaux sociaux'")
        return
    
    get_articles_by_category(
        category=args.category,
        sous_category=args.sous_category,
        output_file=args.output
    )

if __name__ == "__main__":
    main()
