#!/usr/bin/env python3
"""
Script de test complet pour l'API Médicaments & Symptômes
Teste tous les endpoints et types de questions
"""
import requests
import json
import time

BASE_URL = "http://localhost:5000"

def test_endpoint(endpoint, method="GET", data=None, description=""):
    """Test un endpoint et affiche les résultats"""
    print(f"\n{'='*60}")
    print(f"🧪 TEST: {description}")
    print(f"📍 Endpoint: {method} {endpoint}")
    
    try:
        if method == "GET":
            response = requests.get(f"{BASE_URL}{endpoint}")
        elif method == "POST":
            response = requests.post(f"{BASE_URL}{endpoint}", json=data)
        
        print(f"📊 Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ SUCCÈS")
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print("❌ ERREUR")
            print(response.text)
            
    except Exception as e:
        print(f"💥 EXCEPTION: {e}")
    
    time.sleep(0.5)  # Pause entre les tests

def main():
    print("\n" + "="*80)
    print("🏥 TEST COMPLET DE L'API MÉDICAMENTS & SYMPTÔMES")
    print("="*80)
    
    # Tests de base
    test_endpoint("/health", description="Vérification santé de l'API")
    
    # Tests des listes
    test_endpoint("/api/medicaments", description="Liste de tous les médicaments")
    test_endpoint("/api/symptomes", description="Liste de tous les symptômes")
    test_endpoint("/api/patients", description="Liste de tous les patients")
    
    # Tests des détails spécifiques
    test_endpoint("/api/medicament/Paracétamol", description="Détails du Paracétamol")
    test_endpoint("/api/medicament/Ventoline", description="Détails de la Ventoline")
    test_endpoint("/api/symptome/Fièvre", description="Détails du symptôme Fièvre")
    test_endpoint("/api/symptome/MauxDeTête", description="Détails du symptôme Maux de tête")
    test_endpoint("/api/patient/Ali", description="Détails du patient Ali")
    test_endpoint("/api/patient/Fatma", description="Détails du patient Fatma")
    
    # Tests de recherche par maladie
    test_endpoint("/api/search-by-maladie", method="POST", 
                  data={"maladie": "Grippe"}, 
                  description="Recherche pour la maladie Grippe")
    test_endpoint("/api/search-by-maladie", method="POST", 
                  data={"maladie": "Asthme"}, 
                  description="Recherche pour la maladie Asthme")
    
    # Tests de recherche sémantique
    semantic_questions = [
        {"question": "Liste tous les médicaments"},
        {"question": "Liste tous les symptômes"},
        {"question": "Liste tous les patients"},
        {"question": "Quel est le dosage du Paracétamol?"},
        {"question": "Quelle est la durée du traitement Insuline?"},
        {"question": "Quels médicaments traitent la Grippe?"},
        {"question": "Qui présente le symptôme Fièvre?"},
        {"question": "Qui présente le symptôme Toux?"},
        {"question": "Quels sont les symptômes de l'Asthme?"},
        {"question": "Quels sont les symptômes du Diabète?"},
        {"question": "Quels symptômes présente Ali?"},
        {"question": "Quel âge a Fatma?"},
        {"question": "De quelle maladie souffre Ahmed?"},
        {"question": "Quels médicaments peut prendre Ali?"},
        {"question": "Quel médicament traite l'Asthme?"},
        {"question": "Quel est le dosage de l'Amoxicilline?"},
        {"question": "Quelle est la durée du traitement Metformine?"},
        {"question": "Quels médicaments traitent le COVID-19?"},
        {"question": "Qui souffre de Diabète?"},
        {"question": "Quels patients ont de la Fièvre?"}
    ]
    
    print(f"\n{'='*80}")
    print("🔍 TESTS DE RECHERCHE SÉMANTIQUE")
    print("="*80)
    
    for i, q in enumerate(semantic_questions, 1):
        test_endpoint("/api/search", method="POST", 
                      data=q, 
                      description=f"Question {i}: {q['question']}")
    
    print(f"\n{'='*80}")
    print("🎯 TESTS TERMINÉS")
    print("="*80)
    print("\n📊 Résumé des tests:")
    print("- ✅ Endpoint santé")
    print("- ✅ Listes (médicaments, symptômes, patients)")
    print("- ✅ Détails spécifiques")
    print("- ✅ Recherche par maladie")
    print("- ✅ Recherche sémantique (20 questions)")
    print("\n🚀 Si tous les tests sont verts, votre API est fonctionnelle!")

if __name__ == "__main__":
    main()
