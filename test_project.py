#!/usr/bin/env python3
"""
Script de test pour vérifier le bon fonctionnement du scraper
"""

import sys
import os

def test_imports():
    """Teste l'importation de tous les modules"""
    print("🔍 Test des importations...")
    
    try:
        import scraper
        print("✅ scraper.py importé avec succès")
    except ImportError as e:
        print(f"❌ Erreur d'importation scraper.py: {e}")
        return False
    
    try:
        import get_articles
        print("✅ get_articles.py importé avec succès")
    except ImportError as e:
        print(f"❌ Erreur d'importation get_articles.py: {e}")
        return False
    
    try:
        import app
        print("✅ app.py importé avec succès")
    except ImportError as e:
        print(f"❌ Erreur d'importation app.py: {e}")
        return False
    
    return True

def test_scraper_creation():
    """Teste la création d'une instance du scraper"""
    print("\n🔧 Test de création du scraper...")
    
    try:
        from scraper import BlogDuModerateurScraper
        
        # Test sans MongoDB (pour éviter les erreurs de connexion)
        scraper = BlogDuModerateurScraper()
        print("✅ Instance du scraper créée avec succès")
        
        # Test des méthodes de base
        if hasattr(scraper, 'base_url'):
            print(f"✅ URL de base: {scraper.base_url}")
        
        if hasattr(scraper, 'session'):
            print("✅ Session requests créée")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de la création du scraper: {e}")
        return False

def test_requirements():
    """Vérifie que tous les fichiers requis existent"""
    print("\n📁 Test des fichiers requis...")
    
    required_files = [
        'scraper.py',
        'get_articles.py', 
        'app.py',
        'requirements.txt',
        'README.md',
        'templates/index.html'
    ]
    
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file} existe")
        else:
            print(f"❌ {file} manquant")
            missing_files.append(file)
    
    if missing_files:
        print(f"\n⚠️  Fichiers manquants: {', '.join(missing_files)}")
        return False
    
    return True

def main():
    """Fonction principale de test"""
    print("🚀 Test du projet Scraper Blog du Modérateur")
    print("=" * 50)
    
    # Test des fichiers requis
    if not test_requirements():
        print("\n❌ Certains fichiers requis sont manquants")
        return False
    
    # Test des importations
    if not test_imports():
        print("\n❌ Erreurs d'importation détectées")
        return False
    
    # Test de création du scraper
    if not test_scraper_creation():
        print("\n❌ Erreur lors de la création du scraper")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 Tous les tests sont passés avec succès !")
    print("\n📋 Prochaines étapes:")
    print("1. Assurez-vous que MongoDB est installé et en cours d'exécution")
    print("2. Lancez le scraping: python scraper.py")
    print("3. Testez la récupération: python get_articles.py --category 'Marketing'")
    print("4. Lancez l'interface web: python app.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
