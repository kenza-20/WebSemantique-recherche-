#!/usr/bin/env python3
"""
Script de test pour les entités Organes et Effets Secondaires
Teste tous les endpoints et types de questions
"""
import requests
import json
import time

BASE_URL = "http://localhost:5000"

def print_separator(title=""):
    """Affiche un séparateur visuel"""
    print(f"\n{'='*80}")
    if title:
        print(f"🧪 {title}")
        print("="*80)

def test_endpoint(endpoint, method="GET", data=None, description=""):
    """Test un endpoint et affiche les résultats"""
    print(f"\n📍 {description}")
    print(f"   Endpoint: {method} {endpoint}")
    
    try:
        if method == "GET":
            response = requests.get(f"{BASE_URL}{endpoint}")
        elif method == "POST":
            response = requests.post(f"{BASE_URL}{endpoint}", json=data)
        
        print(f"   Status: {response.status_code}", end=" ")
        
        if response.status_code == 200:
            result = response.json()
            print("✅")
            
            # Afficher un résumé
            if 'count' in result:
                print(f"   Résultats: {result['count']} éléments")
            
            # Afficher les premiers résultats
            if 'organes' in result and result['organes']:
                print(f"   Premier organe: {result['organes'][0].get('nom', 'N/A')}")
            elif 'effets' in result and result['effets']:
                print(f"   Premier effet: {result['effets'][0].get('nom', 'N/A')}")
            elif 'details' in result:
                print(f"   Détails: {len(result['details'])} entrées")
            
        else:
            print("❌")
            print(f"   Erreur: {response.text}")
            
    except Exception as e:
        print(f"💥 EXCEPTION: {e}")
    
    time.sleep(0.3)

def test_organes():
    """Teste tous les endpoints des organes"""
    print_separator("TESTS DES ORGANES")
    
    # Liste
    test_endpoint(
        "/api/organes",
        description="Liste de tous les organes"
    )
    
    # Détails spécifiques
    organes = ["Coeur", "Poumons", "Foie", "Cerveau"]
    for organe in organes:
        test_endpoint(
            f"/api/organe/{organe}",
            description=f"Détails de l'organe {organe}"
        )

def test_effets_secondaires():
    """Teste tous les endpoints des effets secondaires"""
    print_separator("TESTS DES EFFETS SECONDAIRES")
    
    # Liste
    test_endpoint(
        "/api/effets-secondaires",
        description="Liste de tous les effets secondaires"
    )
    
    # Détails spécifiques
    effets = ["Somnolence", "NauséesMédicament", "Hypoglycémie"]
    for effet in effets:
        test_endpoint(
            f"/api/effet-secondaire/{effet}",
            description=f"Détails de l'effet {effet}"
        )

def test_recherche_semantique():
    """Teste la recherche sémantique pour organes et effets"""
    print_separator("TESTS DE RECHERCHE SÉMANTIQUE")
    
    questions = [
        # Organes - Liste
        {"question": "Liste tous les organes"},
        {"question": "Quels sont les organes disponibles?"},
        
        # Organes - Fonction
        {"question": "Quelle est la fonction du cœur?"},
        {"question": "Quelle est la fonction des poumons?"},
        {"question": "À quoi sert le foie?"},
        
        # Organes - Localisation
        {"question": "Où se situe le cœur?"},
        {"question": "Où se trouve le cerveau?"},
        
        # Organes - Système
        {"question": "Quel système appartient le cœur?"},
        {"question": "Le foie fait partie de quel système?"},
        
        # Organes - Poids
        {"question": "Quel est le poids du cerveau?"},
        {"question": "Combien pèse le foie?"},
        
        # Organes - Maladies
        {"question": "Quels organes sont affectés par l'Asthme?"},
        {"question": "Quel organe est touché par l'Hypertension?"},
        
        # Effets secondaires - Liste
        {"question": "Liste tous les effets secondaires"},
        {"question": "Quels sont les effets indésirables?"},
        
        # Effets secondaires - Gravité
        {"question": "Quelle est la gravité de la Somnolence?"},
        {"question": "L'Hypoglycémie est-elle grave?"},
        
        # Effets secondaires - Durée
        {"question": "Combien de temps dure la Somnolence?"},
        {"question": "Quelle est la durée de l'Hypoglycémie?"},
        
        # Effets secondaires - Réversibilité
        {"question": "La Somnolence est-elle réversible?"},
        {"question": "L'Hypoglycémie est-elle réversible?"},
        
        # Effets secondaires - Médicaments
        {"question": "Quels sont les effets secondaires du Paracétamol?"},
        {"question": "L'Insuline cause quels effets secondaires?"},
        {"question": "Quels médicaments causent des nausées?"},
        
        # Effets secondaires - Patients
        {"question": "Quels effets secondaires affectent Ali?"},
        {"question": "Qui est affecté par l'Hypoglycémie?"},
    ]
    
    success_count = 0
    total_count = len(questions)
    
    for i, q in enumerate(questions, 1):
        print(f"\n📝 Question {i}/{total_count}: {q['question']}")
        
        try:
            response = requests.post(
                f"{BASE_URL}/api/search",
                json=q
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Status: {response.status_code}")
                
                # Afficher le type d'entité détecté
                if 'entity_type' in result:
                    print(f"   Type détecté: {result['entity_type']}")
                
                # Afficher le nombre de résultats
                if 'queries' in result and result['queries']:
                    print(f"   Requêtes générées: {len(result['queries'])}")
                
                success_count += 1
            else:
                print(f"   ❌ Status: {response.status_code}")
                print(f"   Erreur: {response.text}")
                
        except Exception as e:
            print(f"   💥 Exception: {e}")
        
        time.sleep(0.2)
    
    print(f"\n📊 Résumé: {success_count}/{total_count} questions réussies ({success_count*100//total_count}%)")

def test_integration():
    """Tests d'intégration complexes"""
    print_separator("TESTS D'INTÉGRATION")
    
    # Test 1: Vérifier qu'un organe a bien une maladie associée
    print("\n🔗 Test 1: Organe → Maladie")
    response = requests.get(f"{BASE_URL}/api/organe/Coeur")
    if response.status_code == 200:
        data = response.json()
        if 'details' in data and data['details']:
            if 'maladie' in data['details'][0]:
                print(f"   ✅ Le cœur est affecté par: {data['details'][0]['maladie']}")
            else:
                print("   ⚠️  Pas de maladie associée")
    
    # Test 2: Vérifier qu'un effet secondaire a bien un médicament
    print("\n💊 Test 2: Effet Secondaire → Médicament")
    response = requests.get(f"{BASE_URL}/api/effet-secondaire/Somnolence")
    if response.status_code == 200:
        data = response.json()
        if 'details' in data and data['details']:
            if 'medicament' in data['details'][0]:
                print(f"   ✅ La somnolence est causée par: {data['details'][0]['medicament']}")
            else:
                print("   ⚠️  Pas de médicament associé")
    
    # Test 3: Vérifier qu'un effet secondaire a bien un patient
    print("\n👤 Test 3: Effet Secondaire → Patient")
    response = requests.get(f"{BASE_URL}/api/effet-secondaire/Hypoglycémie")
    if response.status_code == 200:
        data = response.json()
        if 'details' in data and data['details']:
            if 'patient' in data['details'][0]:
                print(f"   ✅ L'hypoglycémie affecte: {data['details'][0]['patient']}")
            else:
                print("   ⚠️  Pas de patient associé")

def test_sparql_direct():
    """Teste les requêtes SPARQL directement dans Fuseki"""
    print_separator("TESTS SPARQL DIRECTS (optionnel)")
    print("\n💡 Pour tester directement dans Fuseki:")
    print("   1. Ouvrir http://localhost:3030")
    print("   2. Sélectionner 'myDataset'")
    print("   3. Aller dans 'Query'")
    print("   4. Coller et exécuter:")
    
    print("\n📋 Requête 1: Liste des organes")
    print("""
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
SELECT ?organe ?nom ?systeme WHERE {
  ?organe a untitled-ontology-5:Organe .
  ?organe untitled-ontology-5:nomOrgane ?nom .
  OPTIONAL { ?organe untitled-ontology-5:système ?systeme . }
}
    """)
    
    print("\n📋 Requête 2: Liste des effets secondaires")
    print("""
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
SELECT ?effet ?nom ?gravite WHERE {
  ?effet a untitled-ontology-5:EffetSecondaire .
  ?effet untitled-ontology-5:nomEffet ?nom .
  OPTIONAL { ?effet untitled-ontology-5:gravitéEffet ?gravite . }
}
    """)

def main():
    """Fonction principale"""
    print("\n" + "="*80)
    print("🏥 TESTS COMPLETS - ORGANES & EFFETS SECONDAIRES")
    print("="*80)
    print(f"\n🌐 Backend: {BASE_URL}")
    print("⏰ Démarrage des tests...\n")
    
    # Vérifier que le backend est accessible
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Backend accessible\n")
        else:
            print("❌ Backend non accessible")
            return
    except Exception as e:
        print(f"❌ Impossible de contacter le backend: {e}")
        print("\n💡 Assurez-vous que le backend Flask est démarré:")
        print("   cd Projet-webSemantique")
        print("   python app_medical.py")
        return
    
    # Exécuter tous les tests
    test_organes()
    test_effets_secondaires()
    test_recherche_semantique()
    test_integration()
    test_sparql_direct()
    
    # Résumé final
    print_separator("TESTS TERMINÉS")
    print("\n✅ Tous les tests ont été exécutés!")
    print("\n📚 Consultez ORGANES_EFFETS_SECONDAIRES.md pour plus de détails")
    print("\n🚀 Prochaines étapes:")
    print("   1. Recharger ontology.ttl dans Fuseki")
    print("   2. Redémarrer le backend Flask")
    print("   3. Tester dans l'interface Angular")
    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    main()
