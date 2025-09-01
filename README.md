# Scraper Blog du Modérateur

Ce projet permet de scraper les articles du site [Blog du Modérateur](https://www.blogdumoderateur.com) et de les stocker dans une base de données MongoDB avec une interface web de recherche.

## Fonctionnalités

### ✅ Fonctionnalités obligatoires
- **Scraping complet des articles** avec extraction de :
  - Titre de l'article
  - Image miniature principale
  - Sommaire de l'article
  - Catégorie et sous-catégorie
  - Résumé/Chapô
  - Date de publication (format AAAA-MM-JJ)
  - Auteur de l'article
  - Contenu de l'article (nettoyé et formaté)
  - Dictionnaire des images avec URLs et légendes
- **Sauvegarde MongoDB** dans la collection `articles`
- **Script de récupération** par catégorie/sous-catégorie

### 🎉 Bonus - Interface web
- **Interface de recherche moderne** avec :
  - Recherche par date (début/fin)
  - Filtrage par auteur
  - Filtrage par catégorie/sous-catégorie
  - Recherche par mots-clés dans le titre
  - Statistiques en temps réel
  - Design responsive

## Installation

### Prérequis
- Python 3.8+
- MongoDB installé et en cours d'exécution
- pip

### Étapes d'installation

1. **Cloner le projet** (si applicable) ou naviguer vers le dossier
```bash
cd WebScrapping
```

2. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

3. **Configurer MongoDB**
- Assurez-vous que MongoDB est installé et en cours d'exécution
- Par défaut, le script se connecte à `mongodb://localhost:27017/`
- La base de données `blog_moderateur` et la collection `articles` seront créées automatiquement

## Utilisation

### 1. Scraping des articles

**Scraper quelques articles de la page d'accueil :**
```bash
python scraper.py
```

**Scraper un nombre spécifique d'articles :**
```python
from scraper import BlogDuModerateurScraper

scraper = BlogDuModerateurScraper()
articles = scraper.scrape_articles(max_articles=20)
scraper.close()
```

**Scraper depuis une catégorie spécifique :**
```python
scraper = BlogDuModerateurScraper()
articles = scraper.scrape_articles(
    max_articles=10, 
    category_url="https://www.blogdumoderateur.com/categorie/marketing/"
)
scraper.close()
```

### 2. Récupération par catégorie

**Via le script en ligne de commande :**
```bash
# Par catégorie
python get_articles.py --category "Marketing"

# Par sous-catégorie
python get_articles.py --sous-category "Réseaux sociaux"

# Avec sauvegarde dans un fichier
python get_articles.py --category "Marketing" --output "marketing_articles"
```

**Via Python :**
```python
from get_articles import get_articles_by_category

# Récupérer tous les articles d'une catégorie
articles = get_articles_by_category(category="Marketing")

# Récupérer tous les articles d'une sous-catégorie
articles = get_articles_by_category(sous_category="Réseaux sociaux")
```

### 3. Interface web (Bonus)

**Lancer l'interface web :**
```bash
python app.py
```

Puis ouvrir votre navigateur à l'adresse : `http://localhost:5000`

**Fonctionnalités de l'interface :**
- ✅ Recherche par date de publication
- ✅ Filtrage par auteur
- ✅ Filtrage par catégorie et sous-catégorie
- ✅ Recherche par mots-clés dans le titre
- ✅ Statistiques en temps réel
- ✅ Design moderne et responsive

## Structure du projet

```
WebScrapping/
├── scraper.py              # Script principal de scraping
├── get_articles.py         # Script de récupération par catégorie
├── app.py                  # Application Flask (interface web)
├── requirements.txt        # Dépendances Python
├── templates/
│   └── index.html         # Template de l'interface web
└── README.md              # Ce fichier
```

## Structure des données

Chaque article est stocké avec la structure suivante :

```json
{
  "url": "https://www.blogdumoderateur.com/article/...",
  "titre": "Titre de l'article",
  "thumbnail": "https://...",
  "sommaire": ["Section 1", "Section 2", ...],
  "categorie": "Marketing",
  "sous_categorie": "Réseaux sociaux",
  "resume": "Résumé de l'article...",
  "date_publication": "2024-01-15",
  "auteur": "Nom de l'auteur",
  "contenu": "Contenu complet de l'article...",
  "images": [
    {
      "url": "https://...",
      "legende": "Description de l'image"
    }
  ],
  "date_scraping": "2024-01-15T10:30:00"
}
```

## Fonctionnalités avancées du scraper

### Gestion robuste des erreurs
- Tentatives multiples pour les requêtes échouées
- Logging détaillé des erreurs
- Gestion des timeouts et erreurs réseau

### Extraction intelligente
- **Sélecteurs multiples** : Le scraper essaie plusieurs sélecteurs CSS pour chaque élément
- **Fallbacks** : Si un sélecteur échoue, il utilise des méthodes alternatives
- **Nettoyage du texte** : Suppression des caractères spéciaux et formatage propre

### Respect du site
- **Pauses entre requêtes** : 2 secondes entre chaque article
- **User-Agent réaliste** : Simulation d'un navigateur réel
- **Gestion des erreurs HTTP** : Respect des codes de statut

## Exemples d'utilisation

### Scraping en lot
```python
from scraper import BlogDuModerateurScraper

scraper = BlogDuModerateurScraper()

# Scraper 50 articles de la page d'accueil
articles = scraper.scrape_articles(max_articles=50)

# Scraper depuis différentes catégories
categories = [
    "https://www.blogdumoderateur.com/categorie/marketing/",
    "https://www.blogdumoderateur.com/categorie/tech/",
    "https://www.blogdumoderateur.com/categorie/business/"
]

for category_url in categories:
    articles = scraper.scrape_articles(max_articles=20, category_url=category_url)

scraper.close()
```

### Recherche avancée
```python
from scraper import BlogDuModerateurScraper

scraper = BlogDuModerateurScraper()

# Articles d'un auteur spécifique
articles_auteur = scraper.collection.find({
    'auteur': {'$regex': 'Jean Dupont', '$options': 'i'}
})

# Articles récents d'une catégorie
articles_recents = scraper.collection.find({
    'categorie': 'Marketing',
    'date_publication': {'$gte': '2024-01-01'}
}).sort('date_publication', -1)

scraper.close()
```

## Dépannage

### Erreur de connexion MongoDB
```
Erreur de connexion MongoDB: [Errno 111] Connection refused
```
**Solution :** Vérifiez que MongoDB est installé et en cours d'exécution.

### Erreur de scraping
```
Erreur lors du scraping de https://...: HTTPError: 403 Forbidden
```
**Solution :** Le site peut avoir détecté le scraping. Attendez quelques minutes et réessayez.

### Aucun article trouvé
```
Aucun article trouvé pour les critères spécifiés
```
**Solution :** Vérifiez que vous avez d'abord scrapé des articles avec `python scraper.py`

## Contribution

Pour contribuer au projet :
1. Fork le projet
2. Créez une branche pour votre fonctionnalité
3. Committez vos changements
4. Poussez vers la branche
5. Ouvrez une Pull Request

## Licence

Ce projet est destiné à des fins éducatives. Respectez les conditions d'utilisation du site web scrapé. 
Le code est libre de droit et à été généré à l'aide claude et remanipuler par Mattei Emilien

## Support

Pour toute question ou problème :
- Vérifiez que MongoDB est en cours d'exécution
- Consultez les logs pour les erreurs détaillées
- Assurez-vous d'avoir installé toutes les dépendances
