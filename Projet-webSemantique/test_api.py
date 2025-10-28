"""
Script de test pour l'API de recherche médicale
"""
import requests
import json

BASE_URL = "http://localhost:5000"

def print_section(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def test_health():
    """Test de santé de l'API"""
    print_section("TEST: Health Check")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def test_list_medicaments():
    """Test de liste des médicaments"""
    print_section("TEST: Liste des Médicaments")
    try:
        response = requests.get(f"{BASE_URL}/api/medicaments")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Nombre de médicaments: {data.get('count', 0)}")
        print(f"Médicaments: {json.dumps(data, indent=2, ensure_ascii=False)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def test_list_symptomes():
    """Test de liste des symptômes"""
    print_section("TEST: Liste des Symptômes")
    try:
        response = requests.get(f"{BASE_URL}/api/symptomes")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Nombre de symptômes: {data.get('count', 0)}")
        print(f"Symptômes: {json.dumps(data, indent=2, ensure_ascii=False)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def test_search_medicament():
    """Test de recherche de médicament"""
    print_section("TEST: Recherche Médicament")
    questions = [
        "Quel est le dosage du Paracétamol?",
        "Quelle est la durée du traitement Insuline?",
        "Liste tous les médicaments"
    ]
    
    for question in questions:
        print(f"\n📝 Question: {question}")
        try:
            response = requests.post(
                f"{BASE_URL}/api/search",
                json={"question": question},
                headers={"Content-Type": "application/json"}
            )
            print(f"Status: {response.status_code}")
            data = response.json()
            print(f"Type: {data.get('entity_type')}")
            print(f"Résultats: {data.get('total_results', 0)}")
            print(f"Réponse: {json.dumps(data, indent=2, ensure_ascii=False)}")
        except Exception as e:
            print(f"❌ Erreur: {e}")
    
    return True

def test_search_symptome():
    """Test de recherche de symptôme"""
    print_section("TEST: Recherche Symptôme")
    questions = [
        "Qui présente le symptôme Fièvre?",
        "Liste tous les symptômes"
    ]
    
    for question in questions:
        print(f"\n📝 Question: {question}")
        try:
            response = requests.post(
                f"{BASE_URL}/api/search",
                json={"question": question},
                headers={"Content-Type": "application/json"}
            )
            print(f"Status: {response.status_code}")
            data = response.json()
            print(f"Type: {data.get('entity_type')}")
            print(f"Résultats: {data.get('total_results', 0)}")
            print(f"Réponse: {json.dumps(data, indent=2, ensure_ascii=False)}")
        except Exception as e:
            print(f"❌ Erreur: {e}")
    
    return True

def test_medicament_details():
    """Test des détails d'un médicament"""
    print_section("TEST: Détails Médicament")
    medicaments = ["Paracétamol", "Insuline"]
    
    for med in medicaments:
        print(f"\n💊 Médicament: {med}")
        try:
            response = requests.get(f"{BASE_URL}/api/medicament/{med}")
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Détails: {json.dumps(data, indent=2, ensure_ascii=False)}")
            else:
                print(f"Erreur: {response.text}")
        except Exception as e:
            print(f"❌ Erreur: {e}")
    
    return True

def test_symptome_details():
    """Test des détails d'un symptôme"""
    print_section("TEST: Détails Symptôme")
    symptomes = ["Fièvre", "Toux"]
    
    for symp in symptomes:
        print(f"\n🩺 Symptôme: {symp}")
        try:
            response = requests.get(f"{BASE_URL}/api/symptome/{symp}")
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Détails: {json.dumps(data, indent=2, ensure_ascii=False)}")
            else:
                print(f"Erreur: {response.text}")
        except Exception as e:
            print(f"❌ Erreur: {e}")
    
    return True

def test_search_by_maladie():
    """Test de recherche par maladie"""
    print_section("TEST: Recherche par Maladie")
    maladies = ["Grippe", "Diabète"]
    
    for maladie in maladies:
        print(f"\n🦠 Maladie: {maladie}")
        try:
            response = requests.post(
                f"{BASE_URL}/api/search-by-maladie",
                json={"maladie": maladie},
                headers={"Content-Type": "application/json"}
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Médicaments: {len(data.get('medicaments', []))}")
                print(f"Symptômes: {len(data.get('symptomes', []))}")
                print(f"Détails: {json.dumps(data, indent=2, ensure_ascii=False)}")
            else:
                print(f"Erreur: {response.text}")
        except Exception as e:
            print(f"❌ Erreur: {e}")
    
    return True

def run_all_tests():
    """Exécute tous les tests"""
    print("\n" + "🧪"*30)
    print("  TESTS DE L'API MÉDICALE")
    print("🧪"*30)
    
    tests = [
        ("Health Check", test_health),
        ("Liste Médicaments", test_list_medicaments),
        ("Liste Symptômes", test_list_symptomes),
        ("Recherche Médicament", test_search_medicament),
        ("Recherche Symptôme", test_search_symptome),
        ("Détails Médicament", test_medicament_details),
        ("Détails Symptôme", test_symptome_details),
        ("Recherche par Maladie", test_search_by_maladie)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
        except Exception as e:
            print(f"❌ Erreur dans {name}: {e}")
            results.append((name, False))
    
    # Résumé
    print_section("RÉSUMÉ DES TESTS")
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {name}")
    
    print(f"\n📊 Score: {passed}/{total} tests réussis")
    
    if passed == total:
        print("\n🎉 Tous les tests sont passés!")
    else:
        print(f"\n⚠️ {total - passed} test(s) échoué(s)")

if __name__ == "__main__":
    print("\n⚠️ Assurez-vous que:")
    print("  1. Fuseki est lancé (http://localhost:3030)")
    print("  2. L'ontologie est chargée dans Fuseki")
    print("  3. L'API Flask est lancée (http://localhost:5000)")
    
    input("\nAppuyez sur Entrée pour commencer les tests...")
    
    run_all_tests()
