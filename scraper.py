import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime
import json
from pymongo import MongoClient
from urllib.parse import urljoin, urlparse
import time
import logging
from typing import Dict, List, Optional

# Configuration du logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
class BlogDuModerateurScraper:
    def __init__(self, mongo_uri: str = "mongodb+srv://dev:6tIOpe6u0P2pszu3@cluster0.ek1ibc2.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"):
        """Initialise le scraper avec la connexion MongoDB"""
        self.base_url = "https://www.blogdumoderateur.com"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Connexion MongoDB
        try:
            self.client = MongoClient(mongo_uri)
            self.db = self.client['blog_moderateur']
            self.collection = self.db['articles']
            logger.info("Connexion MongoDB établie")
        except Exception as e:
            logger.error(f"Erreur de connexion MongoDB: {e}")
            raise
    
    def get_article_links(self, category_url: str = None, max_pages: int = 5) -> List[str]:
        """Récupère les liens des articles depuis la page d'accueil ou une catégorie"""
        article_links = []
        
        if category_url:
            base_url = category_url
        else:
            base_url = self.base_url
        
        for page in range(1, max_pages + 1):
            try:
                if page == 1:
                    url = base_url
                else:
                    url = f"{base_url}page/{page}/"
                
                logger.info(f"Récupération des liens depuis: {url}")
                response = self.session.get(url)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Recherche des liens d'articles
                articles = soup.find_all('article') or soup.find_all('div', class_=re.compile(r'article|post'))
                
                for article in articles:
                    link_elem = article.find('a', href=True)
                    if link_elem:
                        href = link_elem['href']
                        if href.startswith('/'):
                            href = urljoin(self.base_url, href)
                        if self.base_url in href and href not in article_links:
                            article_links.append(href)
                
                # Vérifier s'il y a une page suivante
                next_page = soup.find('a', class_=re.compile(r'next|suivant'))
                if not next_page:
                    break
                    
                time.sleep(1)  # Pause entre les requêtes
                
            except Exception as e:
                logger.error(f"Erreur lors de la récupération des liens page {page}: {e}")
                break
        
        logger.info(f"Total de {len(article_links)} liens d'articles trouvés")
        return article_links
    
    def extract_date(self, soup: BeautifulSoup) -> str:
        """Extrait et formate la date de publication"""
        try:
            # Recherche de la date dans différents sélecteurs
            date_selectors = [
                'time[datetime]',
                '.entry-date',
                '.post-date',
                '.date',
                'meta[property="article:published_time"]'
            ]
            
            for selector in date_selectors:
                date_elem = soup.select_one(selector)
                if date_elem:
                    if selector == 'meta[property="article:published_time"]':
                        date_str = date_elem.get('content', '')
                    else:
                        date_str = date_elem.get('datetime', '') or date_elem.get_text(strip=True)
                    
                    if date_str:
                        # Nettoyer et parser la date
                        date_str = re.sub(r'[^\d\-T:]', '', date_str)
                        try:
                            if 'T' in date_str:
                                date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                            else:
                                date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                            return date_obj.strftime('%Y-%m-%d')
                        except:
                            continue
            
            # Fallback: recherche par regex
            date_patterns = [
                r'(\d{4}-\d{2}-\d{2})',
                r'(\d{2}/\d{2}/\d{4})',
                r'(\d{1,2}\s+\w+\s+\d{4})'
            ]
            
            text_content = soup.get_text()
            for pattern in date_patterns:
                match = re.search(pattern, text_content)
                if match:
                    date_str = match.group(1)
                    try:
                        if '/' in date_str:
                            date_obj = datetime.strptime(date_str, '%d/%m/%Y')
                        else:
                            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                        return date_obj.strftime('%Y-%m-%d')
                    except:
                        continue
            
            return datetime.now().strftime('%Y-%m-%d')
            
        except Exception as e:
            logger.error(f"Erreur lors de l'extraction de la date: {e}")
            return datetime.now().strftime('%Y-%m-%d')
    
    def extract_author(self, soup: BeautifulSoup) -> str:
        """Extrait l'auteur de l'article"""
        try:
            author_selectors = [
                '.author',
                '.post-author',
                '.entry-author',
                'a[rel="author"]',
                'meta[name="author"]',
                '.byline'
            ]
            
            for selector in author_selectors:
                author_elem = soup.select_one(selector)
                if author_elem:
                    if selector == 'meta[name="author"]':
                        return author_elem.get('content', '').strip()
                    else:
                        return author_elem.get_text(strip=True)
            
            # Fallback: recherche dans le texte
            text_content = soup.get_text()
            author_patterns = [
                r'par\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
                r'Par\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
                r'écrit par\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)'
            ]
            
            for pattern in author_patterns:
                match = re.search(pattern, text_content)
                if match:
                    return match.group(1).strip()
            
            return "Auteur inconnu"
            
        except Exception as e:
            logger.error(f"Erreur lors de l'extraction de l'auteur: {e}")
            return "Auteur inconnu"
    
    def extract_categories(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extrait la catégorie et sous-catégorie"""
        try:
            categories = {"categorie": "", "sous_categorie": ""}
            
            # Recherche des catégories dans différents sélecteurs
            category_selectors = [
                '.category',
                '.post-category',
                '.entry-category',
                '.breadcrumb a',
                'meta[property="article:section"]'
            ]
            
            category_links = []
            for selector in category_selectors:
                elems = soup.select(selector)
                for elem in elems:
                    if selector == 'meta[property="article:section"]':
                        category_links.append(elem.get('content', ''))
                    else:
                        category_links.append(elem.get_text(strip=True))
            
            # Nettoyer et filtrer les catégories
            category_links = [cat for cat in category_links if cat and len(cat) > 2]
            
            if len(category_links) >= 2:
                categories["categorie"] = category_links[0]
                categories["sous_categorie"] = category_links[1]
            elif len(category_links) == 1:
                categories["categorie"] = category_links[0]
                categories["sous_categorie"] = category_links[0]
            
            return categories
            
        except Exception as e:
            logger.error(f"Erreur lors de l'extraction des catégories: {e}")
            return {"categorie": "Non classé", "sous_categorie": "Non classé"}
    
    def extract_images(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extrait toutes les images de l'article avec leurs légendes"""
        images = []
        try:
            # Recherche dans le contenu principal de l'article
            content_selectors = [
                '.entry-content',
                '.post-content',
                '.article-content',
                '.content',
                'article'
            ]
            
            content_elem = None
            for selector in content_selectors:
                content_elem = soup.select_one(selector)
                if content_elem:
                    break
            
            if not content_elem:
                content_elem = soup
            
            # Recherche des images
            img_elements = content_elem.find_all('img')
            
            for img in img_elements:
                img_data = {}
                
                # URL de l'image
                img_url = None
                for attr in ['src', 'data-src', 'data-lazy-src', 'data-original']:
                    img_url = img.get(attr)
                    if img_url:
                        break
                
                if img_url:
                    if img_url.startswith('//'):
                        img_url = 'https:' + img_url
                    elif img_url.startswith('/'):
                        img_url = urljoin(self.base_url, img_url)
                    
                    img_data['url'] = img_url
                    
                    # Légende ou texte alternatif
                    caption = img.get('alt', '') or img.get('title', '')
                    
                    # Recherche de la légende dans les éléments parents
                    if not caption:
                        figcaption = img.find_parent('figure').find('figcaption') if img.find_parent('figure') else None
                        if figcaption:
                            caption = figcaption.get_text(strip=True)
                    
                    img_data['legende'] = caption or "Image sans légende"
                    images.append(img_data)
            
            return images
            
        except Exception as e:
            logger.error(f"Erreur lors de l'extraction des images: {e}")
            return []
    
    def clean_text(self, text: str) -> str:
        """Nettoie le texte en supprimant les caractères spéciaux et espaces superflus"""
        if not text:
            return ""
        
        # Supprimer les caractères de contrôle
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
        
        # Remplacer les espaces multiples par un seul espace
        text = re.sub(r'\s+', ' ', text)
        
        # Supprimer les espaces en début et fin
        text = text.strip()
        
        # Nettoyer les caractères spéciaux HTML
        text = text.replace('&nbsp;', ' ')
        text = text.replace('&amp;', '&')
        text = text.replace('&lt;', '<')
        text = text.replace('&gt;', '>')
        text = text.replace('&quot;', '"')
        text = text.replace('&#39;', "'")
        
        return text
    
    def extract_article_content(self, soup: BeautifulSoup) -> str:
        """Extrait le contenu principal de l'article"""
        try:
            # Recherche du contenu principal
            content_selectors = [
                '.entry-content',
                '.post-content',
                '.article-content',
                '.content',
                '.post-body',
                'article'
            ]
            
            content_elem = None
            for selector in content_selectors:
                content_elem = soup.select_one(selector)
                if content_elem:
                    break
            
            if not content_elem:
                # Fallback: recherche par structure
                content_elem = soup.find('main') or soup.find('article') or soup.find('div', class_=re.compile(r'content|post|article'))
            
            if content_elem:
                # Supprimer les éléments non désirés
                for elem in content_elem.find_all(['script', 'style', 'nav', 'header', 'footer', 'aside']):
                    elem.decompose()
                
                # Extraire le texte
                text_parts = []
                for p in content_elem.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li']):
                    text = p.get_text(strip=True)
                    if text and len(text) > 10:  # Filtrer les textes trop courts
                        text_parts.append(text)
                
                content = '\n\n'.join(text_parts)
                return self.clean_text(content)
            
            return ""
            
        except Exception as e:
            logger.error(f"Erreur lors de l'extraction du contenu: {e}")
            return ""
    
    def scrape_article(self, article_url: str) -> Optional[Dict]:
        """Scrape un article complet depuis son URL"""
        try:
            logger.info(f"Scraping de l'article: {article_url}")
            
            response = self.session.get(article_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Titre de l'article
            title_selectors = [
                'h1.entry-title',
                'h1.post-title',
                'h1',
                '.entry-title',
                '.post-title',
                'title'
            ]
            
            title = ""
            for selector in title_selectors:
                title_elem = soup.select_one(selector)
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    break
            
            if not title:
                title = soup.find('title').get_text(strip=True) if soup.find('title') else "Titre non trouvé"
            
            # Image miniature principale
            thumbnail_url = ""
            thumbnail_selectors = [
                'meta[property="og:image"]',
                'meta[name="twitter:image"]',
                '.post-thumbnail img',
                '.entry-thumbnail img',
                '.featured-image img'
            ]
            
            for selector in thumbnail_selectors:
                thumb_elem = soup.select_one(selector)
                if thumb_elem:
                    if selector.startswith('meta'):
                        thumbnail_url = thumb_elem.get('content', '')
                    else:
                        thumbnail_url = thumb_elem.get('src', '') or thumb_elem.get('data-src', '')
                    break
            
            if thumbnail_url.startswith('//'):
                thumbnail_url = 'https:' + thumbnail_url
            elif thumbnail_url.startswith('/'):
                thumbnail_url = urljoin(self.base_url, thumbnail_url)
            
            # Sommaire de l'article
            sommaire = []
            toc_selectors = [
                '.table-of-contents',
                '.sommaire',
                '.toc',
                'nav[role="navigation"]'
            ]
            
            for selector in toc_selectors:
                toc_elem = soup.select_one(selector)
                if toc_elem:
                    for link in toc_elem.find_all('a'):
                        sommaire.append(link.get_text(strip=True))
                    break
            
            # Si pas de sommaire structuré, essayer de le générer depuis les titres
            if not sommaire:
                for h in soup.find_all(['h2', 'h3', 'h4']):
                    sommaire.append(h.get_text(strip=True))
            
            # Extraction des autres éléments
            date_pub = self.extract_date(soup)
            auteur = self.extract_author(soup)
            categories = self.extract_categories(soup)
            contenu = self.extract_article_content(soup)
            images = self.extract_images(soup)
            
            # Résumé/Chapô
            resume = ""
            resume_selectors = [
                '.entry-summary',
                '.post-excerpt',
                '.chapo',
                '.excerpt',
                'meta[name="description"]'
            ]
            
            for selector in resume_selectors:
                resume_elem = soup.select_one(selector)
                if resume_elem:
                    if selector == 'meta[name="description"]':
                        resume = resume_elem.get('content', '')
                    else:
                        resume = resume_elem.get_text(strip=True)
                    break
            
            if not resume and contenu:
                # Prendre les premiers paragraphes comme résumé
                paragraphs = contenu.split('\n\n')[:2]
                resume = ' '.join(paragraphs)[:300] + '...'
            
            # Création de l'objet article
            article_data = {
                'url': article_url,
                'titre': self.clean_text(title),
                'thumbnail': thumbnail_url,
                'sommaire': sommaire,
                'categorie': categories['categorie'],
                'sous_categorie': categories['sous_categorie'],
                'resume': self.clean_text(resume),
                'date_publication': date_pub,
                'auteur': auteur,
                'contenu': contenu,
                'images': images,
                'date_scraping': datetime.now().isoformat()
            }
            
            logger.info(f"Article scrapé avec succès: {title}")
            return article_data
            
        except Exception as e:
            logger.error(f"Erreur lors du scraping de {article_url}: {e}")
            return None
    
    def save_to_mongodb(self, article_data: Dict) -> bool:
        """Sauvegarde l'article dans MongoDB"""
        try:
            # Vérifier si l'article existe déjà
            existing = self.collection.find_one({'url': article_data['url']})
            
            if existing:
                # Mettre à jour l'article existant
                self.collection.update_one(
                    {'url': article_data['url']},
                    {'$set': article_data}
                )
                logger.info(f"Article mis à jour: {article_data['titre']}")
            else:
                # Insérer un nouvel article
                self.collection.insert_one(article_data)
                logger.info(f"Article inséré: {article_data['titre']}")
            
            return True
            
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde MongoDB: {e}")
            return False
    
    def scrape_articles(self, max_articles: int = 10, category_url: str = None) -> List[Dict]:
        """Scrape plusieurs articles"""
        article_links = self.get_article_links(category_url)
        
        if max_articles:
            article_links = article_links[:max_articles]
        
        scraped_articles = []
        
        for i, link in enumerate(article_links, 1):
            logger.info(f"Scraping article {i}/{len(article_links)}")
            
            article_data = self.scrape_article(link)
            if article_data:
                if self.save_to_mongodb(article_data):
                    scraped_articles.append(article_data)
            
            # Pause entre les requêtes pour être respectueux
            time.sleep(2)
        
        logger.info(f"Scraping terminé. {len(scraped_articles)} articles traités.")
        return scraped_articles
    
    def get_articles_by_category(self, category: str = None, sous_category: str = None) -> List[Dict]:
        """Récupère tous les articles d'une catégorie ou sous-catégorie"""
        try:
            query = {}
            
            if category:
                query['categorie'] = {'$regex': category, '$options': 'i'}
            
            if sous_category:
                query['sous_categorie'] = {'$regex': sous_category, '$options': 'i'}
            
            articles = list(self.collection.find(query, {'_id': 0}))
            logger.info(f"Récupération de {len(articles)} articles pour la requête: {query}")
            
            return articles
            
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des articles: {e}")
            return []
    
    def close(self):
        """Ferme la connexion MongoDB"""
        if hasattr(self, 'client'):
            self.client.close()

def main():
    """Fonction principale pour tester le scraper"""
    scraper = BlogDuModerateurScraper()
    
    try:
        # Scraper quelques articles de la page d'accueil
        articles = scraper.scrape_articles(max_articles=5)
        
        # Afficher les résultats
        for article in articles:
            print(f"\n{'='*50}")
            print(f"Titre: {article['titre']}")
            print(f"Auteur: {article['auteur']}")
            print(f"Date: {article['date_publication']}")
            print(f"Catégorie: {article['categorie']}")
            print(f"Sous-catégorie: {article['sous_categorie']}")
            print(f"URL: {article['url']}")
            print(f"Nombre d'images: {len(article['images'])}")
            print(f"Longueur du contenu: {len(article['contenu'])} caractères")
        
        # Test de récupération par catégorie
        print(f"\n{'='*50}")
        print("Test de récupération par catégorie:")
        if articles:
            first_category = articles[0]['categorie']
            category_articles = scraper.get_articles_by_category(category=first_category)
            print(f"Articles trouvés pour la catégorie '{first_category}': {len(category_articles)}")
    
    finally:
        scraper.close()

if __name__ == "__main__":
    main()
