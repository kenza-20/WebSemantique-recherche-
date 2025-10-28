"""
API Flask pour la recherche sémantique de Médicaments et Symptômes
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
from SPARQLWrapper import SPARQLWrapper, JSON
from nlp_medicament_symptome import question_to_sparql_medical
import traceback

app = Flask(__name__)
CORS(app)

# Configuration Fuseki
FUSEKI_ENDPOINT = "http://localhost:3030/myDataset/sparql"

# Préfixe pour les requêtes SPARQL
PREFIX = """PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>"""


def execute_sparql_query(query: str) -> dict:
    """
    Exécute une requête SPARQL sur Fuseki et retourne les résultats en JSON
    """
    try:
        sparql = SPARQLWrapper(FUSEKI_ENDPOINT)
        sparql.setQuery(query)
        sparql.setReturnFormat(JSON)
        results = sparql.query().convert()
        return results
    except Exception as e:
        print(f"❌ Erreur SPARQL: {e}")
        raise


def format_results(sparql_results: dict, entity_type: str) -> dict:
    """
    Formate les résultats SPARQL en format lisible
    """
    bindings = sparql_results.get("results", {}).get("bindings", [])
    
    if not bindings:
        return {"count": 0, "results": []}
    
    formatted = []
    for binding in bindings:
        item = {}
        for var, value in binding.items():
            # Extraire la valeur
            val = value.get("value", "")
            
            # Si c'est une URI, extraire juste le nom
            if val.startswith("http://"):
                val = val.split("#")[-1]
            
            item[var] = val
        
        formatted.append(item)
    
    return {
        "count": len(formatted),
        "entity_type": entity_type,
        "results": formatted
    }


# ==================== ENDPOINTS ====================

@app.route('/health', methods=['GET'])
def health_check():
    """Vérifier que l'API fonctionne"""
    return jsonify({
        "status": "ok",
        "service": "API Médicaments & Symptômes",
        "fuseki_endpoint": FUSEKI_ENDPOINT
    })


@app.route('/api/search', methods=['POST'])
def search():
    """
    Endpoint principal de recherche sémantique
    
    Body JSON:
    {
        "question": "Quel est le dosage du Paracétamol?"
    }
    
    Response:
    {
        "entity_type": "medicament",
        "entities": ["Paracétamol"],
        "results": [...]
    }
    """
    try:
        data = request.get_json()
        question = data.get('question', '').strip()
        
        if not question:
            return jsonify({"error": "Question vide"}), 400
        
        print(f"\n{'='*60}")
        print(f"📝 Question reçue: {question}")
        
        # Transformer la question en requête(s) SPARQL
        nlp_result = question_to_sparql_medical(question)
        
        entity_type = nlp_result.get('entity_type')
        queries = nlp_result.get('queries', [])
        entities = nlp_result.get('entities', [])
        
        print(f"🔍 Type détecté: {entity_type}")
        print(f"🎯 Entités: {entities}")
        
        if entity_type == "unknown":
            return jsonify({
                "error": "Type d'entité non reconnu",
                "suggestion": "Essayez de mentionner 'médicament' ou 'symptôme' dans votre question"
            }), 400
        
        if not queries:
            return jsonify({
                "error": "Impossible de générer une requête SPARQL",
                "entity_type": entity_type
            }), 400
        
        # Exécuter les requêtes
        all_results = []
        for query_obj in queries:
            query = query_obj['query']
            print(f"\n🔎 Requête SPARQL:\n{query}\n")
            
            try:
                sparql_results = execute_sparql_query(query)
                formatted = format_results(sparql_results, entity_type)
                
                if query_obj.get('type') == 'specific':
                    formatted['entity'] = query_obj.get('entity')
                
                all_results.append(formatted)
            except Exception as e:
                print(f"❌ Erreur lors de l'exécution: {e}")
                all_results.append({
                    "error": str(e),
                    "entity": query_obj.get('entity', 'unknown')
                })
        
        # Consolider les résultats
        total_count = sum(r.get('count', 0) for r in all_results)
        
        response = {
            "question": question,
            "entity_type": entity_type,
            "entities": entities,
            "total_results": total_count,
            "results": all_results
        }
        
        print(f"✅ Résultats: {total_count} trouvé(s)")
        
        return jsonify(response)
        
    except Exception as e:
        print(f"❌ Erreur serveur: {e}")
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route('/ask', methods=['POST', 'OPTIONS'])
def ask():
    """
    Endpoint alternatif pour la recherche sémantique (utilisé par le frontend)
    Redirige vers /api/search
    """
    if request.method == 'OPTIONS':
        # Gérer les requêtes preflight CORS
        response = jsonify({'status': 'ok'})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST, OPTIONS')
        return response
    
    # Appeler la fonction search() pour traiter la requête
    return search()


@app.route('/api/medicaments', methods=['GET'])
def list_medicaments():
    """
    Liste tous les médicaments disponibles
    
    Response:
    {
        "count": 3,
        "medicaments": [
            {"uri": "Paracétamol", "nom": "Paracétamol"},
            ...
        ]
    }
    """
    try:
        query = f"""{PREFIX}
SELECT ?medicament ?nom ?dosage ?duree ?maladie WHERE {{
  ?medicament a ?cls .
  ?cls rdfs:subClassOf* untitled-ontology-5:Médicament .
  ?medicament untitled-ontology-5:aNomT ?nom .
  OPTIONAL {{ ?medicament untitled-ontology-5:dosage ?dosage . }}
  OPTIONAL {{ ?medicament untitled-ontology-5:duréeTraitement ?duree . }}
  OPTIONAL {{ ?medicament untitled-ontology-5:traite ?maladie . }}
}}"""
        
        print(f"\n🔎 Liste des médicaments")
        sparql_results = execute_sparql_query(query)
        formatted = format_results(sparql_results, "medicament")
        
        return jsonify({
            "count": formatted['count'],
            "medicaments": formatted['results']
        })
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/symptomes', methods=['GET'])
def list_symptomes():
    """
    Liste tous les symptômes disponibles
    
    Response:
    {
        "count": 2,
        "symptomes": [
            {"uri": "Fièvre", "nom": "Fièvre"},
            ...
        ]
    }
    """
    try:
        query = f"""{PREFIX}
SELECT ?symptome ?nom ?patient ?maladie WHERE {{
  ?symptome a untitled-ontology-5:Symptôme .
  ?symptome untitled-ontology-5:aNomS ?nom .
  OPTIONAL {{ ?patient untitled-ontology-5:présente ?symptome . }}
  OPTIONAL {{ ?maladie untitled-ontology-5:aSymptôme ?symptome . }}
}}"""
        
        print(f"\n🔎 Liste des symptômes")
        sparql_results = execute_sparql_query(query)
        formatted = format_results(sparql_results, "symptome")
        
        return jsonify({
            "count": formatted['count'],
            "symptomes": formatted['results']
        })
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/medicament/<nom>', methods=['GET'])
def get_medicament_details(nom: str):
    """
    Récupère les détails d'un médicament spécifique
    
    Response:
    {
        "nom": "Paracétamol",
        "dosage": "3",
        "duree": "15",
        "traite": ["Grippe"]
    }
    """
    try:
        query = f"""{PREFIX}
SELECT ?nom ?dosage ?duree ?maladie ?type WHERE {{
  untitled-ontology-5:{nom} untitled-ontology-5:aNomT ?nom .
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:dosage ?dosage . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:duréeTraitement ?duree . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:traite ?maladie . }}
  OPTIONAL {{ untitled-ontology-5:{nom} a ?type . }}
}}"""
        
        print(f"\n🔎 Détails du médicament: {nom}")
        sparql_results = execute_sparql_query(query)
        formatted = format_results(sparql_results, "medicament")
        
        if formatted['count'] == 0:
            return jsonify({"error": f"Médicament '{nom}' non trouvé"}), 404
        
        return jsonify({
            "medicament": nom,
            "details": formatted['results']
        })
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/symptome/<nom>', methods=['GET'])
def get_symptome_details(nom: str):
    """
    Récupère les détails d'un symptôme spécifique
    
    Response:
    {
        "nom": "Fièvre",
        "patients": ["Ali", "Lina"],
        "maladies": ["Grippe"]
    }
    """
    try:
        query = f"""{PREFIX}
SELECT ?nom ?patient ?maladie ?age ?sexe WHERE {{
  untitled-ontology-5:{nom} untitled-ontology-5:aNomS ?nom .
  OPTIONAL {{ 
    ?patient untitled-ontology-5:présente untitled-ontology-5:{nom} .
    OPTIONAL {{ ?patient untitled-ontology-5:âgePatient ?age . }}
    OPTIONAL {{ ?patient untitled-ontology-5:aSexe ?sexe . }}
  }}
  OPTIONAL {{ ?maladie untitled-ontology-5:aSymptôme untitled-ontology-5:{nom} . }}
}}"""
        
        print(f"\n🔎 Détails du symptôme: {nom}")
        sparql_results = execute_sparql_query(query)
        formatted = format_results(sparql_results, "symptome")
        
        if formatted['count'] == 0:
            return jsonify({"error": f"Symptôme '{nom}' non trouvé"}), 404
        
        return jsonify({
            "symptome": nom,
            "details": formatted['results']
        })
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/patients', methods=['GET'])
def list_patients():
    """
    Liste tous les patients avec leurs symptômes et maladies
    
    Response:
    {
        "count": 3,
        "patients": [
            {"nom": "Ali", "age": "35", "sexe": "Homme", "symptomes": ["Fièvre", "Maux de tête"], "maladies": ["Grippe"]},
            ...
        ]
    }
    """
    try:
        query = f"""{PREFIX}
SELECT ?patient ?nom ?age ?sexe ?symptome ?maladie WHERE {{
  ?patient a untitled-ontology-5:Patient .
  ?patient untitled-ontology-5:aNom ?nom .
  OPTIONAL {{ ?patient untitled-ontology-5:âgePatient ?age . }}
  OPTIONAL {{ ?patient untitled-ontology-5:aSexe ?sexe . }}
  OPTIONAL {{ ?patient untitled-ontology-5:présente ?symptome . }}
  OPTIONAL {{ ?patient untitled-ontology-5:souffreDe ?maladie . }}
}}"""
        
        print(f"\n🔎 Liste des patients")
        sparql_results = execute_sparql_query(query)
        formatted = format_results(sparql_results, "patient")
        
        return jsonify({
            "count": formatted['count'],
            "patients": formatted['results']
        })
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/patient/<nom>', methods=['GET'])
def get_patient_details(nom: str):
    """
    Récupère les détails d'un patient spécifique
    
    Response:
    {
        "patient": "Ali",
        "details": [
            {"age": "35", "sexe": "Homme", "symptome": "Fièvre", "maladie": "Grippe"},
            {"symptome": "Maux de tête", "maladie": null}
        ]
    }
    """
    try:
        query = f"""{PREFIX}
SELECT ?age ?sexe ?symptome ?maladie ?adresse ?email ?poids ?taille ?telephone WHERE {{
  untitled-ontology-5:{nom} a untitled-ontology-5:Patient .
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:âgePatient ?age . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:aSexe ?sexe . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:présente ?symptome . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:souffreDe ?maladie . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:aAdresse ?adresse . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:aEmail ?email . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:aPoids ?poids . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:aTaille ?taille . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:aTéléphone ?telephone . }}
}}"""
        
        print(f"\n🔎 Détails du patient: {nom}")
        sparql_results = execute_sparql_query(query)
        formatted = format_results(sparql_results, "patient")
        
        if formatted['count'] == 0:
            return jsonify({"error": f"Patient '{nom}' non trouvé"}), 404
        
        return jsonify({
            "patient": nom,
            "details": formatted['results']
        })
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/organes', methods=['GET'])
def list_organes():
    """
    Liste tous les organes avec leurs détails
    
    Response:
    {
        "count": 4,
        "organes": [
            {"nom": "Cœur", "système": "Cardiovasculaire", "fonction": "...", "maladie": "Hypertension"},
            ...
        ]
    }
    """
    try:
        query = f"""{PREFIX}
SELECT ?organe ?nom ?systeme ?fonction ?localisation ?poids ?maladie WHERE {{
  ?organe a untitled-ontology-5:Organe .
  ?organe untitled-ontology-5:nomOrgane ?nom .
  OPTIONAL {{ ?organe untitled-ontology-5:système ?systeme . }}
  OPTIONAL {{ ?organe untitled-ontology-5:fonction ?fonction . }}
  OPTIONAL {{ ?organe untitled-ontology-5:localisation ?localisation . }}
  OPTIONAL {{ ?organe untitled-ontology-5:poidsOrgane ?poids . }}
  OPTIONAL {{ ?organe untitled-ontology-5:affectéPar ?maladie . }}
}}"""
        
        print(f"\n🔎 Liste des organes")
        sparql_results = execute_sparql_query(query)
        formatted = format_results(sparql_results, "organe")
        
        return jsonify({
            "count": formatted['count'],
            "organes": formatted['results']
        })
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/organe/<nom>', methods=['GET'])
def get_organe_details(nom: str):
    """
    Récupère les détails d'un organe spécifique
    
    Response:
    {
        "organe": "Coeur",
        "details": [...]
    }
    """
    try:
        query = f"""{PREFIX}
SELECT ?nom ?systeme ?fonction ?localisation ?taille ?poids ?vascularisation ?innervation ?maladie WHERE {{
  untitled-ontology-5:{nom} a untitled-ontology-5:Organe .
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:nomOrgane ?nom . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:système ?systeme . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:fonction ?fonction . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:localisation ?localisation . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:tailleApproximative ?taille . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:poidsOrgane ?poids . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:vascularisation ?vascularisation . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:innervation ?innervation . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:affectéPar ?maladie . }}
}}"""
        
        print(f"\n🔎 Détails de l'organe: {nom}")
        sparql_results = execute_sparql_query(query)
        formatted = format_results(sparql_results, "organe")
        
        if formatted['count'] == 0:
            return jsonify({"error": f"Organe '{nom}' non trouvé"}), 404
        
        return jsonify({
            "organe": nom,
            "details": formatted['results']
        })
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/effets-secondaires', methods=['GET'])
def list_effets_secondaires():
    """
    Liste tous les effets secondaires avec leurs détails
    
    Response:
    {
        "count": 3,
        "effets": [
            {"nom": "Somnolence", "gravité": "Mineure", "médicament": "Paracétamol", "patient": "Ali"},
            ...
        ]
    }
    """
    try:
        query = f"""{PREFIX}
SELECT ?effet ?nom ?description ?gravite ?frequence ?delai ?duree ?reversible ?arret ?medicament ?patient WHERE {{
  ?effet a untitled-ontology-5:EffetSecondaire .
  ?effet untitled-ontology-5:nomEffet ?nom .
  OPTIONAL {{ ?effet untitled-ontology-5:description ?description . }}
  OPTIONAL {{ ?effet untitled-ontology-5:gravitéEffet ?gravite . }}
  OPTIONAL {{ ?effet untitled-ontology-5:fréquence ?frequence . }}
  OPTIONAL {{ ?effet untitled-ontology-5:délaiApparition ?delai . }}
  OPTIONAL {{ ?effet untitled-ontology-5:duréeTypique ?duree . }}
  OPTIONAL {{ ?effet untitled-ontology-5:réversible ?reversible . }}
  OPTIONAL {{ ?effet untitled-ontology-5:nécessiteArrêtTraitement ?arret . }}
  OPTIONAL {{ ?effet untitled-ontology-5:causéPar ?medicament . }}
  OPTIONAL {{ ?effet untitled-ontology-5:affectePatient ?patient . }}
}}"""
        
        print(f"\n🔎 Liste des effets secondaires")
        sparql_results = execute_sparql_query(query)
        formatted = format_results(sparql_results, "effet")
        
        return jsonify({
            "count": formatted['count'],
            "effets": formatted['results']
        })
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/effet-secondaire/<nom>', methods=['GET'])
def get_effet_secondaire_details(nom: str):
    """
    Récupère les détails d'un effet secondaire spécifique
    
    Response:
    {
        "effet": "Somnolence",
        "details": [...]
    }
    """
    try:
        query = f"""{PREFIX}
SELECT ?nom ?description ?gravite ?frequence ?delai ?duree ?reversible ?arret ?symptomes ?medicament ?patient ?maladie WHERE {{
  untitled-ontology-5:{nom} a untitled-ontology-5:EffetSecondaire .
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:nomEffet ?nom . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:description ?description . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:gravitéEffet ?gravite . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:fréquence ?frequence . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:délaiApparition ?delai . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:duréeTypique ?duree . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:réversible ?reversible . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:nécessiteArrêtTraitement ?arret . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:symptomesAssociés ?symptomes . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:causéPar ?medicament . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:affectePatient ?patient . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:peutConduireA ?maladie . }}
}}"""
        
        print(f"\n🔎 Détails de l'effet secondaire: {nom}")
        sparql_results = execute_sparql_query(query)
        formatted = format_results(sparql_results, "effet")
        
        if formatted['count'] == 0:
            return jsonify({"error": f"Effet secondaire '{nom}' non trouvé"}), 404
        
        return jsonify({
            "effet": nom,
            "details": formatted['results']
        })
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/medecins', methods=['GET'])
def list_medecins():
    """
    Liste tous les médecins avec leurs détails
    
    Response:
    {
        "count": 3,
        "medecins": [
            {"nom": "Dupont", "prenom": "Jean", "specialite": "Médecin généraliste", "tarif": 25.0},
            ...
        ]
    }
    """
    try:
        query = f"""{PREFIX}
SELECT ?medecin ?nom ?prenom ?specialite ?experience ?tarif ?conventionne ?horaires ?telephone ?email WHERE {{
  ?medecin a untitled-ontology-5:Médecin .
  OPTIONAL {{ ?medecin untitled-ontology-5:nomMedecin ?nom . }}
  OPTIONAL {{ ?medecin untitled-ontology-5:prenomMedecin ?prenom . }}
  OPTIONAL {{ ?medecin untitled-ontology-5:spécialité ?specialite . }}
  OPTIONAL {{ ?medecin untitled-ontology-5:annéesExpérience ?experience . }}
  OPTIONAL {{ ?medecin untitled-ontology-5:tarifConsultation ?tarif . }}
  OPTIONAL {{ ?medecin untitled-ontology-5:conventionné ?conventionne . }}
  OPTIONAL {{ ?medecin untitled-ontology-5:horairesConsultation ?horaires . }}
  OPTIONAL {{ ?medecin untitled-ontology-5:telephoneMedecin ?telephone . }}
  OPTIONAL {{ ?medecin untitled-ontology-5:emailMedecin ?email . }}
}}"""
        
        print(f"\n🔎 Liste des médecins")
        sparql_results = execute_sparql_query(query)
        formatted = format_results(sparql_results, "medecin")
        
        return jsonify({
            "count": formatted['count'],
            "medecins": formatted['results']
        })
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/medecin/<nom>', methods=['GET'])
def get_medecin_details(nom: str):
    """
    Récupère les détails d'un médecin spécifique
    
    Response:
    {
        "medecin": "DrDupont",
        "details": [...]
    }
    """
    try:
        query = f"""{PREFIX}
SELECT ?nom ?prenom ?specialite ?licence ?ordre ?experience ?diplome ?universite 
       ?telephone ?email ?horaires ?tarif ?conventionne ?patient ?maladie ?traitement WHERE {{
  untitled-ontology-5:{nom} a untitled-ontology-5:Médecin .
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:nomMedecin ?nom . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:prenomMedecin ?prenom . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:spécialité ?specialite . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:numeroLicence ?licence . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:numeroOrdre ?ordre . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:annéesExpérience ?experience . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:diplome ?diplome . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:universitéDiplome ?universite . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:telephoneMedecin ?telephone . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:emailMedecin ?email . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:horairesConsultation ?horaires . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:tarifConsultation ?tarif . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:conventionné ?conventionne . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:soigne ?patient . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:diagnostique ?maladie . }}
  OPTIONAL {{ untitled-ontology-5:{nom} untitled-ontology-5:prescrit ?traitement . }}
}}"""
        
        print(f"\n🔎 Détails du médecin: {nom}")
        sparql_results = execute_sparql_query(query)
        formatted = format_results(sparql_results, "medecin")
        
        if formatted['count'] == 0:
            return jsonify({"error": f"Médecin '{nom}' non trouvé"}), 404
        
        return jsonify({
            "medecin": nom,
            "details": formatted['results']
        })
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/consultations', methods=['GET'])
def list_consultations():
    """
    Liste toutes les consultations avec leurs détails
    
    Response:
    {
        "count": 3,
        "consultations": [
            {"date": "2025-01-15", "medecin": "DrDupont", "patient": "Ali", "type": "Première visite"},
            ...
        ]
    }
    """
    try:
        query = f"""{PREFIX}
SELECT ?consultation ?date ?heureDebut ?duree ?medecin ?patient ?maladie ?type ?prix ?urgence WHERE {{
  ?consultation a untitled-ontology-5:Consultation .
  OPTIONAL {{ ?consultation untitled-ontology-5:dateConsultation ?date . }}
  OPTIONAL {{ ?consultation untitled-ontology-5:heureDebut ?heureDebut . }}
  OPTIONAL {{ ?consultation untitled-ontology-5:dureeMinutes ?duree . }}
  OPTIONAL {{ ?consultation untitled-ontology-5:effectuéePar ?medecin . }}
  OPTIONAL {{ ?consultation untitled-ontology-5:concernePatient ?patient . }}
  OPTIONAL {{ ?consultation untitled-ontology-5:diagnostiqueMaladie ?maladie . }}
  OPTIONAL {{ ?consultation untitled-ontology-5:typeConsultation ?type . }}
  OPTIONAL {{ ?consultation untitled-ontology-5:prixConsultation ?prix . }}
  OPTIONAL {{ ?consultation untitled-ontology-5:urgence ?urgence . }}
}}"""
        
        print(f"\n🔎 Liste des consultations")
        sparql_results = execute_sparql_query(query)
        formatted = format_results(sparql_results, "consultation")
        
        return jsonify({
            "count": formatted['count'],
            "consultations": formatted['results']
        })
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/consultation/<id>', methods=['GET'])
def get_consultation_details(id: str):
    """
    Récupère les détails d'une consultation spécifique
    
    Response:
    {
        "consultation": "Consultation001",
        "details": [...]
    }
    """
    try:
        query = f"""{PREFIX}
SELECT ?date ?heureDebut ?heureFin ?duree ?motif ?diagnostic ?notes ?examen ?prix 
       ?urgence ?type ?ordonnance ?medecin ?patient ?maladie ?symptome ?traitement WHERE {{
  untitled-ontology-5:{id} a untitled-ontology-5:Consultation .
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:dateConsultation ?date . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:heureDebut ?heureDebut . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:heureFin ?heureFin . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:dureeMinutes ?duree . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:motifConsultation ?motif . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:diagnosticPosé ?diagnostic . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:notesMedicales ?notes . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:examenClinique ?examen . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:prixConsultation ?prix . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:urgence ?urgence . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:typeConsultation ?type . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:ordonnanceEmise ?ordonnance . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:effectuéePar ?medecin . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:concernePatient ?patient . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:diagnostiqueMaladie ?maladie . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:identifieSymptome ?symptome . }}
  OPTIONAL {{ untitled-ontology-5:{id} untitled-ontology-5:aboutitTraitement ?traitement . }}
}}"""
        
        print(f"\n🔎 Détails de la consultation: {id}")
        sparql_results = execute_sparql_query(query)
        formatted = format_results(sparql_results, "consultation")
        
        if formatted['count'] == 0:
            return jsonify({"error": f"Consultation '{id}' non trouvée"}), 404
        
        return jsonify({
            "consultation": id,
            "details": formatted['results']
        })
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/search-by-maladie', methods=['POST'])
def search_by_maladie():
    """
    Recherche les médicaments qui traitent une maladie
    et les symptômes associés à cette maladie
    
    Body JSON:
    {
        "maladie": "Grippe"
    }
    
    Response:
    {
        "maladie": "Grippe",
        "medicaments": [...],
        "symptomes": [...]
    }
    """
    try:
        data = request.get_json()
        maladie = data.get('maladie', '').strip()
        
        if not maladie:
            return jsonify({"error": "Nom de maladie requis"}), 400
        
        # Requête pour les médicaments
        query_med = f"""{PREFIX}
SELECT ?medicament ?nom WHERE {{
  ?medicament untitled-ontology-5:traite untitled-ontology-5:{maladie} .
  ?medicament untitled-ontology-5:aNomT ?nom .
}}"""
        
        # Requête pour les symptômes
        query_symp = f"""{PREFIX}
SELECT ?symptome ?nom WHERE {{
  untitled-ontology-5:{maladie} untitled-ontology-5:aSymptôme ?symptome .
  ?symptome untitled-ontology-5:aNomS ?nom .
}}"""
        
        print(f"\n🔎 Recherche pour la maladie: {maladie}")
        
        med_results = execute_sparql_query(query_med)
        symp_results = execute_sparql_query(query_symp)
        
        med_formatted = format_results(med_results, "medicament")
        symp_formatted = format_results(symp_results, "symptome")
        
        return jsonify({
            "maladie": maladie,
            "medicaments": med_formatted['results'],
            "symptomes": symp_formatted['results']
        })
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return jsonify({"error": str(e)}), 500


# ==================== MAIN ====================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🏥 API Médicaments & Symptômes - Démarrage")
    print("="*60)
    print(f"📍 Fuseki endpoint: {FUSEKI_ENDPOINT}")
    print(f"🌐 Serveur: http://localhost:5000")
    print("="*60 + "\n")
    
    app.run(debug=True, port=5000)
