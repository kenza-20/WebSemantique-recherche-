# app.py
from flask import Flask, request, jsonify
from SPARQLWrapper import SPARQLWrapper, JSON
from flask_cors import CORS
import spacy
import unidecode
import re
import os
import requests
import ast
from flask import Flask, request, jsonify
from SPARQLWrapper import SPARQLWrapper, JSON
from flask_cors import CORS
import spacy
import re
import requests
import json
import config
# Optional local model imports (try to load transformers at import time)
model_pipeline = None
MODEL_LOADED = False
try:
    from transformers import pipeline
    import torch

    def load_local_model():
        """Attempt to load google/flan-t5-small locally. Uses GPU if available, otherwise CPU."""
        global model_pipeline, MODEL_LOADED
        try:
            device = 0 if torch.cuda.is_available() else -1
            model_name = os.environ.get('LOCAL_HF_MODEL', 'google/flan-t5-small')
            print(f"🔄 Loading local model {model_name} (device={'cuda' if device==0 else 'cpu'})...")
            model_pipeline = pipeline(
                "text2text-generation",
                model=model_name,
                device=device
            )
            MODEL_LOADED = True
            print("✅ Local model loaded successfully")
        except Exception as e:
            print(f"❌ Failed to load local model: {e}")
            MODEL_LOADED = False

    # Try to load model at import time but do not crash the app if it fails.
    try:
        load_local_model()
    except Exception:
        MODEL_LOADED = False
except Exception:
    # transformers/torch not installed — local model disabled
    print("ℹ️ transformers or torch not installed; local model support disabled.")
    model_pipeline = None
    MODEL_LOADED = False

app = Flask(__name__)
CORS(app)
print("🌍 CORS activé")

# --------------------- Configuration Fuseki ---------------------
FUSEKI_ENDPOINT = "http://localhost:3030/myDataset/sparql"

# --------------------- SpaCy français ---------------------
nlp = spacy.load("fr_core_news_md")

# --------------------- Dictionnaire propriétés ---------------------
PROPERTY_MAP = {
    "aNom": ["nom", "prénom"],
    "aEmail": ["email", "courriel"],
    "aGroupeSanguin": ["groupe sanguin", "blood type"],
    "âgePatient": ["âge", "age", "anniversaire", "date de naissance"],
    "aPoids": ["poids", "masse"],
    "aTaille": ["taille", "grandeur"],
    "aSexe": ["sexe", "genre"],
    "aTéléphone": ["téléphone", "portable", "numéro"],
    "souffreDe": ["souffre", "maladie", "atteint de", "condition"]
}

PREFIX = """PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>"""

# --------------------- Fonction Ollama ---------------------
def ask_ollama(question: str) -> str:
    """
    Utilise Ollama pour générer une requête SPARQL à partir d'une question en langage naturel.
    """
    try:
        context = """
        Je travaille avec une ontologie médicale avec la structure suivante :
- Les patients ont les propriétés : aNom, aEmail, aGroupeSanguin, âgePatient, aPoids, aTaille, aSexe, aTéléphone, souffreDe
- Les patients connus sont : Ali, Lina, Said

Voici des exemples de requêtes SPARQL valides pour différents types de questions :

Exemple 1 – 1 patient, 1 propriété :
Question : Quel est le groupe sanguin de Ali ?
Requête SPARQL :
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
SELECT ?aGroupeSanguin WHERE {
  untitled-ontology-5:Ali untitled-ontology-5:aGroupeSanguin ?aGroupeSanguin .
}

Exemple 2 – Multi-patients, même propriété :
Question : Quel est le groupe sanguin de Lina et Ali ?
Requête SPARQL :
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
SELECT ?aGroupeSanguin_Ali ?aGroupeSanguin_Lina WHERE {
  untitled-ontology-5:Ali untitled-ontology-5:aGroupeSanguin ?aGroupeSanguin_Ali .
  untitled-ontology-5:Lina untitled-ontology-5:aGroupeSanguin ?aGroupeSanguin_Lina .
}

Exemple 3 – 1 patient, plusieurs propriétés :
Question : Quel est le groupe sanguin et l'âge de Ali ?
Requête SPARQL :
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
SELECT ?aGroupeSanguin ?âgePatient WHERE {
  untitled-ontology-5:Ali untitled-ontology-5:aGroupeSanguin ?aGroupeSanguin .
  untitled-ontology-5:Ali untitled-ontology-5:âgePatient ?âgePatient .
}

Exemple 4 – Questions mixtes (multi-patients, multi-propriétés) :
Question : Quel est le groupe sanguin et l'âge de Lina et Ali ?
Requête SPARQL :
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
SELECT ?aGroupeSanguin_Ali ?âgePatient_Ali ?aGroupeSanguin_Lina ?âgePatient_Lina WHERE {
  untitled-ontology-5:Ali untitled-ontology-5:aGroupeSanguin ?aGroupeSanguin_Ali .
  untitled-ontology-5:Ali untitled-ontology-5:âgePatient ?âgePatient_Ali .
  untitled-ontology-5:Lina untitled-ontology-5:aGroupeSanguin ?aGroupeSanguin_Lina .
  untitled-ontology-5:Lina untitled-ontology-5:âgePatient ?âgePatient_Lina .
}

Important :
- Toujours utiliser les propriétés exactes avec les accents, par exemple 'âgePatient'
- Toujours préfixer les propriétés et les noms de patients avec 'untitled-ontology-5:'
- Utiliser des points '.' à la fin de chaque triplet
- Une ligne par triplet
- Pour plusieurs patients, utiliser une variable distincte par patient (ex: ?aGroupeSanguin_Ali, ?aGroupeSanguin_Lina)

Génère maintenant une requête SPARQL pour répondre à la question suivante. Retourne **uniquement la requête SPARQL**, rien d'autre.
Question : {QUESTION}
        """

        prompt = f"{context}\nQuestion: {question}\nRéponse en SPARQL:"
        print("\n🧠 Envoi à Ollama...")
        print(f"👉 Question: {question}\n")

        response = requests.post(
            'http://localhost:11434/api/generate',
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False
            }
        )

        if response.status_code == 200:
            sparql_query = response.json()["response"].strip()
            print("📄 Requête brute générée par Ollama :")
            print("-----------------------------------")
            print(sparql_query)
            print("-----------------------------------")
            sparql_query = sanitize_ollama_sparql(sparql_query)
            print("✅ Requête SPARQL après nettoyage :")
            print("-----------------------------------")
            print(sparql_query)
            print("-----------------------------------\n")
            return sparql_query
        else:
            print(f"❌ Erreur Ollama: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Erreur lors de l'appel à Ollama: {e}")
        return None

# --------------------- Nettoyage SPARQL ---------------------
def sanitize_ollama_sparql(sparql_query: str) -> str:
    """
    Normalise une requête SPARQL générée par Ollama:
    - ajoute le PREFIX si absent
    - remplace les noms de propriétés non préfixés
    - corrige les variables invalides
    - supprime le point final après la dernière accolade (erreur SPARQL)
    """
    if not sparql_query:
        return sparql_query

    q = sparql_query.strip()

    # Ajouter le préfixe si absent
    if "PREFIX" not in q.upper():
        q = PREFIX + "\n" + q

    # Remplacer les propriétés connues seulement si ce n'est pas une variable
    for prop in PROPERTY_MAP.keys():
        pattern = rf'(?<![:\w?-]){re.escape(prop)}(?![:\w?-])'
        replace = f"untitled-ontology-5:{prop}"
        q = re.sub(pattern, replace, q)

    # Corriger les variables SPARQL invalides (tirets)
    q = re.sub(r'\?([\w-]+)', lambda m: '?' + m.group(1).replace('-', '_'), q)

    # Normaliser les guillemets
    q = q.replace('“', '"').replace('”', '"').replace("’", "'")

    # 🚫 Supprimer le point final après la dernière accolade (erreur SPARQL)
    q = re.sub(r'\}\s*\.\s*$', '}', q)

    return q


# --------------------- Génération SPARQL multi-patients/propriétés ---------------------
# --------------------- Génération SPARQL via Ollama ---------------------
def question_to_sparql(question: str):
    """
    Convertit une question en requêtes SPARQL multi-patients / multi-propriétés.
    1️⃣ Tente d'abord de générer la requête via Ollama
    2️⃣ Si échec, retombe sur la logique classique de détection des propriétés/patients
    """
    if not question.strip():
        return None

    print("\n🧠 Envoi à Ollama pour question patient...")
    print(f"👉 Question: {question}\n")

    # 🧠 Étape 1 : tentative de génération via Ollama
    sparql_query = ask_ollama(question)

    if not sparql_query:
        print("⚠️ Ollama n’a pas généré de requête SPARQL. Tentative de fallback (méthode classique)...")

        # 🧩 Fallback : génération classique
        q_norm = question.lower()

        # 1️⃣ Détection des patients
        known_names = ["lina", "ali", "said"]
        patients_positions = {}
        for name in known_names:
            pos = q_norm.find(name)
            if pos != -1:
                patients_positions[name.capitalize()] = pos

        # Si aucun patient trouvé → spaCy
        if not patients_positions:
            doc = nlp(question)
            for ent in doc.ents:
                if ent.label_ == "PER":
                    patients_positions[ent.text.strip().capitalize()] = q_norm.find(ent.text.lower())

        if not patients_positions:
            return None

        # 2️⃣ Détection des propriétés
        detected_props_positions = []
        for prop, keywords in PROPERTY_MAP.items():
            for keyword in keywords:
                for match in re.finditer(re.escape(keyword), q_norm):
                    detected_props_positions.append({"prop": prop, "pos": match.start()})

        if not detected_props_positions:
            return None

        # 3️⃣ Association propriété → patient
        patient_props_map = {patient: [] for patient in patients_positions}

        if len(detected_props_positions) == 1 and len(patients_positions) > 1:
            # ✅ Une seule propriété mais plusieurs patients → appliquer à tous
            single_prop = detected_props_positions[0]["prop"]
            for patient in patient_props_map:
                patient_props_map[patient].append(single_prop)
        else:
            # Cas normal : associer chaque propriété au patient le plus proche
            for item in detected_props_positions:
                prop_pos = item["pos"]
                closest_patient = None
                min_distance = float('inf')
                for patient, patient_pos in patients_positions.items():
                    distance = abs(prop_pos - patient_pos)
                    if distance < min_distance:
                        min_distance = distance
                        closest_patient = patient
                if closest_patient:
                    patient_props_map[closest_patient].append(item["prop"])

        # Supprimer les patients sans propriétés
        patient_props_map = {p: props for p, props in patient_props_map.items() if props}

        # 4️⃣ Génération de la requête SPARQL
        select_vars = []
        triple_patterns = []

        for patient, props in patient_props_map.items():
            for prop in props:
                var_name = f"?{prop}_{patient}" if len(patients_positions) > 1 else f"?{prop}"
                select_vars.append(var_name)
                triple_patterns.append(f"untitled-ontology-5:{patient} untitled-ontology-5:{prop} {var_name} .")

        select_vars_str = " ".join(select_vars)
        triple_patterns_str = "\n  ".join(triple_patterns)
        sparql_query = f"{PREFIX}\nSELECT {select_vars_str} WHERE {{\n  {triple_patterns_str}\n}}"

    # 🖨️ Affichage final (Ollama ou fallback)
    print("📄 Requête finale (Ollama ou fallback) :")
    print("----------------------------------------")
    print(sparql_query)
    print("----------------------------------------\n")

    return [{"patient": "multi", "query": sparql_query.strip()}]



# --------------------- Interroger Fuseki ---------------------
def query_fuseki(sparql_query: str):
    try:
        print("🚀 Envoi de la requête à Fuseki :")
        print(sparql_query)
        print("-----------------------------------------------------")

        fuseki = SPARQLWrapper(FUSEKI_ENDPOINT)
        fuseki.setQuery(sparql_query)
        fuseki.setReturnFormat(JSON)
        results = fuseki.query().convert()

        print("✅ Réponse Fuseki brute :", json.dumps(results, indent=2, ensure_ascii=False))
        print("-----------------------------------------------------")

        values = []
        for binding in results["results"]["bindings"]:
            record = {}
            for var, val in binding.items():
                record[var] = val["value"]
            values.append(record)

        return values
    except Exception as e:
        print(f"❌ Erreur Fuseki : {e}")
        return []

# --------------------- Routes Flask ---------------------
@app.route('/')
def home():
    return jsonify({"message": "Bienvenue sur l'API du projet Web Sémantique !"})

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    if not data or "question" not in data:
        return jsonify({"error": "Le champ 'question' est requis."}), 400

    question = data["question"].strip()
    if not question:
        return jsonify({"error": "La question ne peut pas être vide."}), 400

    sparql_queries = question_to_sparql(question)
    if not sparql_queries:
        return jsonify({"error": "Je ne comprends pas la question."}), 400

    all_responses = {}
    sparql_list = []

    for entry in sparql_queries:
        query = entry["query"]
        sparql_list.append(query)
        res = query_fuseki(query)
        all_responses = res if res else "Aucune donnée trouvée."

    return jsonify({
        "question": question,
        "SPARQL": sparql_list,
        "response": all_responses
    })


# --------------------- Dictionnaire propriétés pour ExamenMedical ---------------------
EXAM_PROPERTY_MAP = {
    "idExamen": ["id examen", "numéro examen", "code examen"],
    "typeExamen": ["type examen", "nature examen", "genre examen"],
    "dateExamen": ["date examen", "date du test", "date de réalisation"],
    "résultat": ["résultat examen", "résultat", "conclusion"],
    "valeurNormale": ["valeur normale", "norme", "valeur standard"],
    "valeurMesuree": ["valeur mesurée", "mesure", "valeur obtenue"],
    "unité": ["unité", "unités", "mesure en"],
    "urgent": ["urgent", "prioritaire", "urgence"],
    "coût": ["coût", "prix", "tarif"],
    "laboratoire": ["laboratoire", "centre médical", "clinique"],
    "effectuéSur": ["effectué sur", "patient", "réalisé sur"],
    "détecte": ["détecte", "diagnostic", "maladie détectée"]
}

PREFIX = """PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>"""

# --------------------- Fonction Ollama ---------------------
def ask_ollama_exam(question: str) -> str:
    try:
        context = """
Je travaille avec une ontologie médicale contenant des examens médicaux :
- Les examens ont les propriétés : idExamen, typeExamen, dateExamen, résultat, valeurNormale, valeurMesuree, unité, urgent, coût, laboratoire, effectuéSur, détecte
- Les examens connus sont : ExamCliniqueMohamed, ExamEchoLina, ExamIRMKenza, ExamSanguinAli

Voici des exemples de requêtes SPARQL valides pour différents types de questions :

Exemple 1 – 1 examen, 1 propriété :
Question : Quel est le type de l'Examen1 ?
Requête SPARQL :
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
SELECT ?typeExamen WHERE {
  untitled-ontology-5:Examen1 untitled-ontology-5:typeExamen ?typeExamen .
}

Exemple 2 – Multi-examens, même propriété :
Question : Quel est le type des ExamEchoLina et ExamSanguinAli ?
Requête SPARQL :
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
SELECT ?typeExamen_ExamEchoLina ?typeExamen_ExamSanguinAli WHERE {
  untitled-ontology-5:ExamEchoLina untitled-ontology-5:typeExamen ?typeExamen_ExamEchoLina .
  untitled-ontology-5:ExamSanguinAli untitled-ontology-5:typeExamen ?typeExamen_ExamSanguinAli .
}

Exemple 3 – 1 examen, plusieurs propriétés :
Question : Quel est le type et le résultat de ExamIRMKenza ?
Requête SPARQL :
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
SELECT ?typeExamen ?résultat WHERE {
  untitled-ontology-5:ExamIRMKenza untitled-ontology-5:typeExamen ?typeExamen .
  untitled-ontology-5:ExamIRMKenza untitled-ontology-5:résultat ?résultat .
}

Exemple 4 – Questions mixtes (multi-examens, multi-propriétés) :
Question : Quel est le type et le résultat de ExamEchoLina et ExamSanguinAli ?
Requête SPARQL :
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
SELECT ?typeExamen_ExamEchoLina ?résultat_ExamEchoLina ?typeExamen_ExamSanguinAli ?résultat_ExamSanguinAli WHERE {
  untitled-ontology-5:ExamEchoLina untitled-ontology-5:typeExamen ?typeExamen_ExamEchoLina .
  untitled-ontology-5:ExamEchoLina untitled-ontology-5:résultat ?résultat_ExamEchoLina .
  untitled-ontology-5:ExamSanguinAli untitled-ontology-5:typeExamen ?typeExamen_ExamSanguinAli .
  untitled-ontology-5:ExamSanguinAli untitled-ontology-5:résultat ?résultat_ExamSanguinAli .
}

Important :
- Toujours préfixer les propriétés et les noms d'examen avec 'untitled-ontology-5:'
- Utiliser des points '.' à la fin de chaque triplet
- Une ligne par triplet
- Pour plusieurs examens, utiliser une variable distincte par examen (ex: ?typeExamen_ExamEchoLina, ?résultat_ExamEchoLina)

Génère maintenant une requête SPARQL pour répondre à la question suivante. Retourne **uniquement la requête SPARQL**, rien d'autre.
Question : {QUESTION}
"""

        prompt = f"{context}\nQuestion: {question}\nRéponse en SPARQL:"
        print("\n🧠 Envoi à Ollama pour examen médical...")
        print(f"👉 Question: {question}\n")

        response = requests.post(
            'http://localhost:11434/api/generate',
            json={"model": "llama3", "prompt": prompt, "stream": False}
        )

        if response.status_code == 200:
            sparql_query = response.json()["response"].strip()
            sparql_query = sanitize_ollama_sparql_exam(sparql_query)
            return sparql_query
        else:
            print(f"❌ Erreur Ollama: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Erreur lors de l'appel à Ollama: {e}")
        return None

# --------------------- Nettoyage SPARQL ---------------------
def sanitize_ollama_sparql_exam(sparql_query: str) -> str:
    if not sparql_query:
        return sparql_query
    q = sparql_query.strip()
    if "PREFIX" not in q.upper():
        q = PREFIX + "\n" + q
    for prop in EXAM_PROPERTY_MAP.keys():
        pattern = rf'(?<![:\w?-]){re.escape(prop)}(?![:\w?-])'
        replace = f"untitled-ontology-5:{prop}"
        q = re.sub(pattern, replace, q)
    q = re.sub(r'\?([\w-]+)', lambda m: '?' + m.group(1).replace('-', '_'), q)
    q = q.replace('“', '"').replace('”', '"').replace("’", "'")

    # 🚫 Supprimer le point final après la dernière accolade (erreur SPARQL)
    q = re.sub(r'\}\s*\.\s*$', '}', q)

    return q


# --------------------- Génération SPARQL multi-examens/propriétés ---------------------
# --------------------- Génération SPARQL via Ollama ---------------------
def question_to_sparql_exam(question: str):
    if not question.strip():
        return None

    print("\n🧠 Envoi à Ollama pour examen médical...")
    print(f"👉 Question: {question}\n")

    # Appel à Ollama pour générer la requête SPARQL
    sparql_query = ask_ollama_exam(question)

    if not sparql_query:
        print("⚠️ Ollama n’a pas généré de requête SPARQL. Tentative de fallback (méthode classique)...")
        # Si Ollama échoue, on retombe sur la logique classique de détection de propriétés
        q_norm = question.lower()
        known_exams = ["examclinique", "examecho", "examirm", "examsanguin"]
        exams_positions = {}
        for name in known_exams:
            pos = q_norm.find(name)
            if pos != -1:
                exams_positions[name.capitalize()] = pos

        if not exams_positions:
            return None

        detected_props_positions = []
        for prop, keywords in EXAM_PROPERTY_MAP.items():
            for keyword in keywords:
                for match in re.finditer(re.escape(keyword), q_norm):
                    detected_props_positions.append({"prop": prop, "pos": match.start()})

        if not detected_props_positions:
            return None

        exam_props_map = {exam: [] for exam in exams_positions}

        for item in detected_props_positions:
            prop_pos = item["pos"]
            closest_exam = None
            min_distance = float('inf')
            for exam, exam_pos in exams_positions.items():
                distance = abs(prop_pos - exam_pos)
                if distance < min_distance:
                    min_distance = distance
                    closest_exam = exam
            if closest_exam:
                exam_props_map[closest_exam].append(item["prop"])

        exam_props_map = {e: props for e, props in exam_props_map.items() if props}

        select_vars = []
        triple_patterns = []

        for exam, props in exam_props_map.items():
            for prop in props:
                var_name = f"?{prop}_{exam}" if len(exams_positions) > 1 else f"?{prop}"
                select_vars.append(var_name)
                triple_patterns.append(f"untitled-ontology-5:{exam} untitled-ontology-5:{prop} {var_name} .")

        select_vars_str = " ".join(select_vars)
        triple_patterns_str = "\n  ".join(triple_patterns)
        sparql_query = f"{PREFIX}\nSELECT {select_vars_str} WHERE {{\n  {triple_patterns_str}\n}}"

    print("📄 Requête finale (Ollama ou fallback) :")
    print("----------------------------------------")
    print(sparql_query)
    print("----------------------------------------\n")

    return [{"examen": "multi", "query": sparql_query.strip()}]


# --------------------- Interroger Fuseki ---------------------
def query_fuseki_exam(sparql_query: str):
    try:
        print("🚀 Envoi de la requête à Fuseki pour examen médical :")
        print(sparql_query)
        print("-----------------------------------------------------")

        fuseki = SPARQLWrapper(FUSEKI_ENDPOINT)
        fuseki.setQuery(sparql_query)
        fuseki.setReturnFormat(JSON)
        results = fuseki.query().convert()

        print("✅ Réponse Fuseki brute :", json.dumps(results, indent=2, ensure_ascii=False))
        print("-----------------------------------------------------")

        values = []
        for binding in results["results"]["bindings"]:
            record = {}
            for var, val in binding.items():
                record[var] = val["value"]
            values.append(record)

        return values
    except Exception as e:
        print(f"❌ Erreur Fuseki : {e}")
        return []

# --------------------- Routes Flask pour ExamenMedical ---------------------
@app.route("/ask_exam", methods=["POST"])
def ask_exam():
    data = request.get_json()
    if not data or "question" not in data:
        return jsonify({"error": "Le champ 'question' est requis."}), 400

    question = data["question"].strip()
    if not question:
        return jsonify({"error": "La question ne peut pas être vide."}), 400

    sparql_queries = question_to_sparql_exam(question)
    if not sparql_queries:
        return jsonify({"error": "Je ne comprends pas la question."}), 400

    all_responses = {}
    sparql_list = []

    for entry in sparql_queries:
        query = entry["query"]
        sparql_list.append(query)
        res = query_fuseki_exam(query)
        all_responses = res if res else "Aucune donnée trouvée."

    return jsonify({
        "question": question,
        "SPARQL": sparql_list,
        "response": all_responses
    })


# ---------------------traitements ---------------------
# --------------------- Map des propriétés des traitements ---------------------
TRAITEMENT_PROPERTY_MAP = {
    "aNomT": ["nom", "nom du traitement", "traitement"],
    "dosage": ["dosage", "quantité", "dose"],
    "duréeTraitement": ["durée", "durée du traitement", "temps de traitement"],
    "fréquence": ["fréquence", "nombre de fois", "intervalle"],
    "typeTraitement": ["type", "type de traitement", "classe"],
    # Object properties
    "traite": ["traite", "agit sur", "soigne"],
    "prescritPour": ["prescrit pour", "indiqué pour", "contre", "pour"]
}

# --------------------- Fonction Ollama pour Traitement ---------------------
def ask_ollama_traitement(question: str) -> str:
    """
    Envoie la question à Ollama et retourne uniquement la requête SPARQL.
    """
    try:
        context = """
Je travaille avec une ontologie médicale contenant des traitements :
- Les traitements ont les propriétés : aNomT, dosage, duréeTraitement, fréquence, typeTraitement
- Les traitements connus sont : Antihypertenseur, Dialyse, Ventoline, Paracétamol, Insuline, DouleurAbdominale

Voici des exemples de requêtes SPARQL valides pour différents types de questions :

Exemple 1 – 1 traitement, 1 propriété :
Question : Quel est le dosage de Antihypertenseur ?
Requête SPARQL :
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
SELECT ?dosage WHERE {
  untitled-ontology-5:Antihypertenseur untitled-ontology-5:dosage ?dosage .
}

Exemple 2 – Multi-traitements, même propriété :
Question : Quel est le dosage de Ventoline et Insuline ?
Requête SPARQL :
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
SELECT ?dosage_Ventoline ?dosage_Insuline WHERE {
  untitled-ontology-5:Ventoline untitled-ontology-5:dosage ?dosage_Ventoline .
  untitled-ontology-5:Insuline untitled-ontology-5:dosage ?dosage_Insuline .
}

Important :
- Toujours préfixer les propriétés et les noms de traitement avec 'untitled-ontology-5:'
- Utiliser des points '.' à la fin de chaque triplet
- Une ligne par triplet
- Pour plusieurs traitements, utiliser une variable distincte par traitement

Retourne uniquement la requête SPARQL, rien d'autre.
"""
        prompt = f"{context}\nQuestion: {question}\nRéponse en SPARQL:"

        print("\n🧠 Envoi à Ollama pour traitement médical...")
        print(f"👉 Question: {question}\n")

        response = requests.post(
            'http://localhost:11434/api/generate',
            json={"model": "llama3", "prompt": prompt, "stream": False}
        )

        if response.status_code == 200:
            raw_sparql = response.json().get("response", "").strip()
            sparql_query = sanitize_ollama_sparql_traitement(raw_sparql)
            if sparql_query:
                return sparql_query
            else:
                print("⚠️ Ollama n’a pas généré de SPARQL valide.")
                return None
        else:
            print(f"❌ Erreur Ollama: {response.status_code}")
            return None

    except Exception as e:
        print(f"❌ Erreur lors de l'appel à Ollama: {e}")
        return None


# --------------------- Nettoyage SPARQL Traitement ---------------------
def sanitize_ollama_sparql_traitement(sparql_query: str) -> str:
    if not sparql_query:
        return sparql_query
    q = sparql_query.strip()
    if "PREFIX" not in q.upper():
        q = PREFIX + "\n" + q
    for prop in TRAITEMENT_PROPERTY_MAP.keys():
        pattern = rf'(?<![:\w?-]){re.escape(prop)}(?![:\w?-])'
        replace = f"untitled-ontology-5:{prop}"
        q = re.sub(pattern, replace, q)
    q = re.sub(r'\?([\w-]+)', lambda m: '?' + m.group(1).replace('-', '_'), q)
    q = q.replace('“', '"').replace('”', '"').replace("’", "'")
    q = re.sub(r'\}\s*\.\s*$', '}', q)
    return q

# --------------------- Génération SPARQL multi-traitements/propriétés ---------------------
def question_to_sparql_traitement(question: str):
    if not question.strip():
        return None

    print("\n🧠 Envoi à Ollama pour traitement médical...")
    print(f"👉 Question: {question}\n")

    sparql_query = ask_ollama_traitement(question)

    if not sparql_query:
        print("⚠️ Ollama n’a pas généré de requête SPARQL. Tentative de fallback...")

        q_norm = question.lower()
        known_treatments = ["antihypertenseur", "dialyse", "ventoline", "paracétamol", "insuline", "douleurabdominale"]
        treatments_positions = {}
        for name in known_treatments:
            pos = q_norm.find(name)
            if pos != -1:
                treatments_positions[name.capitalize()] = pos

        if not treatments_positions:
            return None

        detected_props_positions = []
        for prop, keywords in TRAITEMENT_PROPERTY_MAP.items():
            for keyword in keywords:
                for match in re.finditer(re.escape(keyword), q_norm):
                    detected_props_positions.append({"prop": prop, "pos": match.start()})

        if not detected_props_positions:
            return None

        treatment_props_map = {t: [] for t in treatments_positions}

        for item in detected_props_positions:
            prop_pos = item["pos"]
            closest_treatment = None
            min_distance = float('inf')
            for t, t_pos in treatments_positions.items():
                distance = abs(prop_pos - t_pos)
                if distance < min_distance:
                    min_distance = distance
                    closest_treatment = t
            if closest_treatment:
                treatment_props_map[closest_treatment].append(item["prop"])

        treatment_props_map = {t: props for t, props in treatment_props_map.items() if props}

        select_vars = []
        triple_patterns = []

        for t, props in treatment_props_map.items():
            for prop in props:
                var_name = f"?{prop}_{t}" if len(treatments_positions) > 1 else f"?{prop}"
                select_vars.append(var_name)
                triple_patterns.append(f"untitled-ontology-5:{t} untitled-ontology-5:{prop} {var_name} .")

        select_vars_str = " ".join(select_vars)
        triple_patterns_str = "\n  ".join(triple_patterns)
        sparql_query = f"{PREFIX}\nSELECT {select_vars_str} WHERE {{\n  {triple_patterns_str}\n}}"

    print("📄 Requête finale (Ollama ou fallback) :")
    print("----------------------------------------")
    print(sparql_query)
    print("----------------------------------------\n")

    return [{"traitement": "multi", "query": sparql_query.strip()}]

# --------------------- Interroger Fuseki Traitement ---------------------
def query_fuseki_traitement(sparql_query: str):
    try:
        print("🚀 Envoi de la requête à Fuseki pour traitement médical :")
        print(sparql_query)
        print("-----------------------------------------------------")

        fuseki = SPARQLWrapper(FUSEKI_ENDPOINT)
        fuseki.setQuery(sparql_query)
        fuseki.setReturnFormat(JSON)
        results = fuseki.query().convert()

        print("✅ Réponse Fuseki brute :", json.dumps(results, indent=2, ensure_ascii=False))
        print("-----------------------------------------------------")

        values = []
        for binding in results["results"]["bindings"]:
            record = {}
            for var, val in binding.items():
                record[var] = val["value"]
            values.append(record)

        return values
    except Exception as e:
        print(f"❌ Erreur Fuseki : {e}")
        return []

# --------------------- Route Flask Traitement ---------------------
@app.route("/ask_traitement", methods=["POST"])
def ask_traitement():
    data = request.get_json()
    if not data or "question" not in data:
        return jsonify({"error": "Le champ 'question' est requis."}), 400

    question = data["question"].strip()
    if not question:
        return jsonify({"error": "La question ne peut pas être vide."}), 400

    sparql_queries = question_to_sparql_traitement(question)
    if not sparql_queries:
        return jsonify({"error": "Je ne comprends pas la question."}), 400

    all_responses = {}
    sparql_list = []

    for entry in sparql_queries:
        query = entry["query"]
        sparql_list.append(query)
        res = query_fuseki_traitement(query)
        all_responses = res if res else "Aucune donnée trouvée."

    return jsonify({
        "question": question,
        "SPARQL": sparql_list,
        "response": all_responses
    })







### CRUD endpoints for Maladie and Traitement

@app.route('/maladies', methods=['GET'])
def list_maladies():
    q = f"{PREFIX}\nSELECT ?m ?grav WHERE {{ ?m a untitled-ontology-5:Maladie . OPTIONAL {{ ?m untitled-ontology-5:gravitéMaladie ?grav }} }}"
    res = query_fuseki(q)
    if res is None:
        return jsonify({'error': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503
    # simplify results: extract local name
    out = []
    for b in res:
        uri = b.get('m')
        name = uri.split('#')[-1] if '#' in uri else uri.split('/')[-1]
        out.append({'name': name, 'gravitéMaladie': b.get('grav', '')})
    return jsonify(out)


@app.route('/maladie/<string:name>', methods=['GET'])
def get_maladie(name):
    subj = name
    q = f"{PREFIX}\nSELECT ?p ?o WHERE {{ untitled-ontology-5:{subj} ?p ?o . }}"
    res = query_fuseki(q)
    if res is None:
        return jsonify({'error': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503
    if not res:
        return jsonify({'error': 'Not found or no data for that maladie.'}), 404
    data = {}
    for b in res:
        p = b.get('p')
        o = b.get('o')
        # keep local predicate name
        pred = p.split('#')[-1] if '#' in p else p
        data[pred] = o
    return jsonify({'name': name, 'data': data})


@app.route('/maladie', methods=['POST'])
def create_maladie():
    body = request.get_json() or {}
    name = body.get('name')
    grav = body.get('gravitéMaladie', '')
    if not name:
        return jsonify({'error': "'name' is required"}), 400
    # Server-side uniqueness check: ASK if the resource already exists
    ask_q = f"{PREFIX}\nASK WHERE {{ untitled-ontology-5:{name} ?p ?o . }}"
    exists = ask_fuseki(ask_q)
    if exists is None:
        return jsonify({'error': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503
    if exists:
        return jsonify({'error': 'resource already exists'}), 409
    # Build INSERT DATA
    rdf_prefix = "PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>"
    insert = f"{PREFIX}\n{rdf_prefix}\nINSERT DATA {{ untitled-ontology-5:{name} rdf:type untitled-ontology-5:Maladie ."
    if grav:
        safe_grav = str(grav).replace('"', '\\"')
        insert += f" untitled-ontology-5:{name} untitled-ontology-5:gravitéMaladie \"{safe_grav}\" ."
    insert += " }"
    ok = update_fuseki(insert)
    if ok:
        return jsonify({'status': 'created', 'name': name}), 201
    return jsonify({'error': 'failed to insert'}), 500


@app.route('/maladie/<string:name>', methods=['PUT'])
def update_maladie(name):
    body = request.get_json() or {}
    grav = body.get('gravitéMaladie', None)
    # Partial update: only change predicates provided in the request body.
    # Fetch current predicates for the subject
    q = f"{PREFIX}\nSELECT ?p ?o WHERE {{ untitled-ontology-5:{name} ?p ?o . }}"
    res = query_fuseki(q)
    if res is None:
        return jsonify({'error': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503

    current = {}
    for b in res:
        p = b.get('p')
        o = b.get('o')
        pred = p.split('#')[-1] if '#' in p else p
        current[pred] = o

    deletes = []
    inserts = []
    rdf_prefix = "PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>"

    # gravitéMaladie handling: only update if key present in body
    if 'gravitéMaladie' in body:
        new_grav = body.get('gravitéMaladie')
        old_grav = current.get('gravitéMaladie')
        if (new_grav is None) or (isinstance(new_grav, str) and new_grav == ''):
            if old_grav:
                safe_old = str(old_grav).replace('"', '\\"')
                deletes.append(f"untitled-ontology-5:{name} untitled-ontology-5:gravitéMaladie \"{safe_old}\" .")
        else:
            if old_grav and str(old_grav) != str(new_grav):
                safe_old = str(old_grav).replace('"', '\\"')
                deletes.append(f"untitled-ontology-5:{name} untitled-ontology-5:gravitéMaladie \"{safe_old}\" .")
            safe_new = str(new_grav).replace('"', '\\"')
            inserts.append(f"untitled-ontology-5:{name} untitled-ontology-5:gravitéMaladie \"{safe_new}\" .")

    # Execute targeted DELETE and INSERT if needed
    ok = True
    if deletes:
        delete_q = f"{PREFIX}\nDELETE DATA {{ {' '.join(deletes)} }}"
        ok = ok and update_fuseki(delete_q)
    if inserts:
        insert_q = f"{PREFIX}\n{rdf_prefix}\nINSERT DATA {{ {' '.join(inserts)} }}"
        ok = ok and update_fuseki(insert_q)

    if ok:
        return jsonify({'status': 'updated'})
    return jsonify({'error': 'update failed'}), 500


@app.route('/maladie/<string:name>', methods=['DELETE'])
def delete_maladie(name):
    delete = f"{PREFIX}\nDELETE WHERE {{ untitled-ontology-5:{name} ?p ?o . }}"
    ok = update_fuseki(delete)
    if ok:
        return jsonify({'status': 'deleted'})
    return jsonify({'error': 'delete failed'}), 500


### Traitement CRUD

@app.route('/traitements', methods=['GET'])
def list_traitements():
    q = f"{PREFIX}\nSELECT ?t ?nom ?dos ?dur WHERE {{ ?t a untitled-ontology-5:Traitement . OPTIONAL {{ ?t untitled-ontology-5:aNomT ?nom }} OPTIONAL {{ ?t untitled-ontology-5:dosage ?dos }} OPTIONAL {{ ?t untitled-ontology-5:duréeTraitement ?dur }} }}"
    res = query_fuseki(q)
    if res is None:
        return jsonify({'error': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503
    out = []
    for b in res:
        uri = b.get('t')
        name = uri.split('#')[-1] if '#' in uri else uri.split('/')[-1]
        out.append({'name': name, 'aNomT': b.get('nom', ''), 'dosage': b.get('dos', ''), 'duréeTraitement': b.get('dur', '')})
    return jsonify(out)


@app.route('/traitement/<string:name>', methods=['GET'])
def get_traitement(name):
    q = f"{PREFIX}\nSELECT ?p ?o WHERE {{ untitled-ontology-5:{name} ?p ?o . }}"
    res = query_fuseki(q)
    if res is None:
        return jsonify({'error': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503
    if not res:
        return jsonify({'error': 'Not found or no data for that traitement.'}), 404
    data = {}
    for b in res:
        p = b.get('p')
        o = b.get('o')
        pred = p.split('#')[-1] if '#' in p else p
        data[pred] = o
    return jsonify({'name': name, 'data': data})


@app.route('/traitement', methods=['POST'])
def create_traitement():
    body = request.get_json() or {}
    name = body.get('name')
    anomt = body.get('aNomT', '')
    dosage = body.get('dosage', '')
    duree = body.get('duréeTraitement', None)
    traite = body.get('traite', None)  # maladie name
    if not name:
        return jsonify({'error': "'name' is required"}), 400
    # Server-side uniqueness check: ASK if the resource already exists
    ask_q = f"{PREFIX}\nASK WHERE {{ untitled-ontology-5:{name} ?p ?o . }}"
    exists = ask_fuseki(ask_q)
    if exists is None:
        return jsonify({'error': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503
    if exists:
        return jsonify({'error': 'resource already exists'}), 409
    rdf_prefix = "PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>"
    insert = f"{PREFIX}\n{rdf_prefix}\nINSERT DATA {{ untitled-ontology-5:{name} rdf:type untitled-ontology-5:Traitement ."
    if anomt:
        safe = str(anomt).replace('"', '\\"')
        insert += f" untitled-ontology-5:{name} untitled-ontology-5:aNomT \"{safe}\" ."
    if dosage:
        insert += f" untitled-ontology-5:{name} untitled-ontology-5:dosage \"{dosage}\" ."
    if duree is not None:
        insert += f" untitled-ontology-5:{name} untitled-ontology-5:duréeTraitement {int(duree)} ."
    if traite:
        insert += f" untitled-ontology-5:{name} untitled-ontology-5:traite untitled-ontology-5:{traite} ."
    insert += " }"
    ok = update_fuseki(insert)
    if ok:
        return jsonify({'status': 'created', 'name': name}), 201
    return jsonify({'error': 'failed to insert'}), 500


@app.route('/traitement/<string:name>', methods=['PUT'])
def update_traitement(name):
    body = request.get_json() or {}
    # Partial update: modify only provided predicates
    q = f"{PREFIX}\nSELECT ?p ?o WHERE {{ untitled-ontology-5:{name} ?p ?o . }}"
    res = query_fuseki(q)
    if res is None:
        return jsonify({'error': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503

    current = {}
    for b in res:
        p = b.get('p')
        o = b.get('o')
        pred = p.split('#')[-1] if '#' in p else p
        current[pred] = o

    deletes = []
    inserts = []
    rdf_prefix = "PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>"

    # aNomT
    if 'aNomT' in body:
        new_nom = body.get('aNomT')
        old_nom = current.get('aNomT')
        if (new_nom is None) or (isinstance(new_nom, str) and new_nom == ''):
            if old_nom:
                safe_old = str(old_nom).replace('"', '\\"')
                deletes.append(f"untitled-ontology-5:{name} untitled-ontology-5:aNomT \"{safe_old}\" .")
        else:
            if old_nom and str(old_nom) != str(new_nom):
                safe_old = str(old_nom).replace('"', '\\"')
                deletes.append(f"untitled-ontology-5:{name} untitled-ontology-5:aNomT \"{safe_old}\" .")
            safe_new = str(new_nom).replace('"', '\\"')
            inserts.append(f"untitled-ontology-5:{name} untitled-ontology-5:aNomT \"{safe_new}\" .")

    # dosage
    if 'dosage' in body:
        new_dos = body.get('dosage')
        old_dos = current.get('dosage')
        if (new_dos is None) or (isinstance(new_dos, str) and new_dos == ''):
            if old_dos:
                safe_old = str(old_dos).replace('"', '\\"')
                deletes.append(f"untitled-ontology-5:{name} untitled-ontology-5:dosage \"{safe_old}\" .")
        else:
            if old_dos and str(old_dos) != str(new_dos):
                safe_old = str(old_dos).replace('"', '\\"')
                deletes.append(f"untitled-ontology-5:{name} untitled-ontology-5:dosage \"{safe_old}\" .")
            safe_new = str(new_dos).replace('"', '\\"')
            inserts.append(f"untitled-ontology-5:{name} untitled-ontology-5:dosage \"{safe_new}\" .")

    # duréeTraitement (integer)
    if 'duréeTraitement' in body:
        new_dur = body.get('duréeTraitement')
        old_dur = current.get('duréeTraitement')
        if new_dur is None or new_dur == '':
            if old_dur:
                deletes.append(f"untitled-ontology-5:{name} untitled-ontology-5:duréeTraitement {int(old_dur)} .")
        else:
            if old_dur and str(old_dur) != str(new_dur):
                deletes.append(f"untitled-ontology-5:{name} untitled-ontology-5:duréeTraitement {int(old_dur)} .")
            inserts.append(f"untitled-ontology-5:{name} untitled-ontology-5:duréeTraitement {int(new_dur)} .")

    # traite (resource)
    if 'traite' in body:
        new_traite = body.get('traite')
        old_traite = current.get('traite')
        if (new_traite is None) or (isinstance(new_traite, str) and new_traite == ''):
            if old_traite:
                # old_traite may be a full URI or local name
                if old_traite.startswith('http'):
                    deletes.append(f"untitled-ontology-5:{name} untitled-ontology-5:traite <{old_traite}> .")
                else:
                    deletes.append(f"untitled-ontology-5:{name} untitled-ontology-5:traite untitled-ontology-5:{old_traite} .")
        else:
            if old_traite and str(old_traite) != str(new_traite):
                if old_traite.startswith('http'):
                    deletes.append(f"untitled-ontology-5:{name} untitled-ontology-5:traite <{old_traite}> .")
                else:
                    deletes.append(f"untitled-ontology-5:{name} untitled-ontology-5:traite untitled-ontology-5:{old_traite} .")
            # insert new relation as a resource
            inserts.append(f"untitled-ontology-5:{name} untitled-ontology-5:traite untitled-ontology-5:{new_traite} .")

    ok = True
    if deletes:
        delete_q = f"{PREFIX}\nDELETE DATA {{ {' '.join(deletes)} }}"
        ok = ok and update_fuseki(delete_q)
    if inserts:
        insert_q = f"{PREFIX}\n{rdf_prefix}\nINSERT DATA {{ {' '.join(inserts)} }}"
        ok = ok and update_fuseki(insert_q)

    if ok:
        return jsonify({'status': 'updated'})
    return jsonify({'error': 'update failed'}), 500


@app.route('/traitement/<string:name>', methods=['DELETE'])
def delete_traitement(name):
    delete = f"{PREFIX}\nDELETE WHERE {{ untitled-ontology-5:{name} ?p ?o . }}"
    ok = update_fuseki(delete)
    if ok:
        return jsonify({'status': 'deleted'})
    return jsonify({'error': 'delete failed'}), 500


### ImpactEnvironnemental CRUD


@app.route('/impacts', methods=['GET'])
def list_impacts():
    q = f"{PREFIX}\nSELECT ?i ?niv WHERE {{ ?i a untitled-ontology-5:ImpactEnvironnemental . OPTIONAL {{ ?i untitled-ontology-5:niveauImpact ?niv }} }}"
    res = query_fuseki(q)
    if res is None:
        return jsonify({'error': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503
    out = []
    for b in res:
        uri = b.get('i')
        name = uri.split('#')[-1] if '#' in uri else uri.split('/')[-1]
        out.append({'name': name, 'niveauImpact': b.get('niv', '')})
    return jsonify(out)


@app.route('/environnements', methods=['GET'])
def list_environnements():
    """List all Environnement individuals and their linked impacts (if any).
    Useful for debugging name conventions in the Fuseki dataset.
    """
    q = f"{PREFIX}\nSELECT ?e ?imp ?niv WHERE {{ ?e a untitled-ontology-5:Environnement . OPTIONAL {{ ?e untitled-ontology-5:aPourImpact ?imp . OPTIONAL {{ ?imp untitled-ontology-5:niveauImpact ?niv }} }} }} LIMIT 500"
    res = query_fuseki(q)
    if res is None:
        return jsonify({'error': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503
    out = []
    for b in res:
        euri = b.get('e')
        ename = euri.split('#')[-1] if euri and '#' in euri else (euri.split('/')[-1] if euri else '')
        impuri = b.get('imp')
        impname = impuri.split('#')[-1] if impuri and '#' in impuri else (impuri.split('/')[-1] if impuri else '')
        out.append({'environnement': ename, 'impact': impname, 'niveauImpact': b.get('niv', '')})
    # dedupe by environnement
    dedup = {}
    for row in out:
        env = row['environnement']
        if env not in dedup:
            dedup[env] = {'environnement': env, 'impacts': []}
        if row['impact']:
            dedup[env]['impacts'].append({'impact': row['impact'], 'niveauImpact': row.get('niveauImpact', '')})
    return jsonify(list(dedup.values()))


@app.route('/impact/<string:name>', methods=['GET'])
def get_impact(name):
    q = f"{PREFIX}\nSELECT ?p ?o WHERE {{ untitled-ontology-5:{name} ?p ?o . }}"
    res = query_fuseki(q)
    if res is None:
        return jsonify({'error': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503
    if not res:
        return jsonify({'error': 'Not found or no data for that impact.'}), 404
    data = {}
    for b in res:
        p = b.get('p')
        o = b.get('o')
        pred = p.split('#')[-1] if '#' in p else p
        data[pred] = o
    return jsonify({'name': name, 'data': data})


@app.route('/impact', methods=['POST'])
def create_impact():
    body = request.get_json() or {}
    name = body.get('name')
    niveau = body.get('niveauImpact', '')
    if not name:
        return jsonify({'error': "'name' is required"}), 400
    ask_q = f"{PREFIX}\nASK WHERE {{ untitled-ontology-5:{name} ?p ?o . }}"
    exists = ask_fuseki(ask_q)
    if exists is None:
        return jsonify({'error': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503
    if exists:
        return jsonify({'error': 'resource already exists'}), 409
    rdf_prefix = "PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>"
    insert = f"{PREFIX}\n{rdf_prefix}\nINSERT DATA {{ untitled-ontology-5:{name} rdf:type untitled-ontology-5:ImpactEnvironnemental ."
    if niveau:
        safe = str(niveau).replace('"', '\\"')
        insert += f" untitled-ontology-5:{name} untitled-ontology-5:niveauImpact \"{safe}\" ."
    insert += " }"
    ok = update_fuseki(insert)
    if ok:
        return jsonify({'status': 'created', 'name': name}), 201
    return jsonify({'error': 'failed to insert'}), 500


@app.route('/impact/<string:name>', methods=['PUT'])
def update_impact(name):
    body = request.get_json() or {}
    # Partial update: only niveauImpact for now
    q = f"{PREFIX}\nSELECT ?p ?o WHERE {{ untitled-ontology-5:{name} ?p ?o . }}"
    res = query_fuseki(q)
    if res is None:
        return jsonify({'error': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503
    current = {}
    for b in res:
        p = b.get('p')
        o = b.get('o')
        pred = p.split('#')[-1] if '#' in p else p
        current[pred] = o

    deletes = []
    inserts = []
    rdf_prefix = "PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>"

    if 'niveauImpact' in body:
        new_val = body.get('niveauImpact')
        old_val = current.get('niveauImpact')
        if (new_val is None) or (isinstance(new_val, str) and new_val == ''):
            if old_val:
                safe_old = str(old_val).replace('"', '\\"')
                deletes.append(f"untitled-ontology-5:{name} untitled-ontology-5:niveauImpact \"{safe_old}\" .")
        else:
            if old_val and str(old_val) != str(new_val):
                safe_old = str(old_val).replace('"', '\\"')
                deletes.append(f"untitled-ontology-5:{name} untitled-ontology-5:niveauImpact \"{safe_old}\" .")
            safe_new = str(new_val).replace('"', '\\"')
            inserts.append(f"untitled-ontology-5:{name} untitled-ontology-5:niveauImpact \"{safe_new}\" .")

    ok = True
    if deletes:
        delete_q = f"{PREFIX}\nDELETE DATA {{ {' '.join(deletes)} }}"
        ok = ok and update_fuseki(delete_q)
    if inserts:
        insert_q = f"{PREFIX}\n{rdf_prefix}\nINSERT DATA {{ {' '.join(inserts)} }}"
        ok = ok and update_fuseki(insert_q)

    if ok:
        return jsonify({'status': 'updated'})
    return jsonify({'error': 'update failed'}), 500


@app.route('/impact/<string:name>', methods=['DELETE'])
def delete_impact(name):
    delete = f"{PREFIX}\nDELETE WHERE {{ untitled-ontology-5:{name} ?p ?o . }}"
    ok = update_fuseki(delete)
    if ok:
        return jsonify({'status': 'deleted'})
    return jsonify({'error': 'delete failed'}), 500


### Note: AI endpoints removed (no external or local AI suggestions remain)


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint that probes Fuseki with a lightweight SPARQL query.
    Returns 200 with triple count when Fuseki is reachable, otherwise 503.
    """
    test_query = 'SELECT (COUNT(*) AS ?c) WHERE { ?s ?p ?o }'
    res = query_fuseki(test_query)
    if res is None:
        return jsonify({'status': 'unavailable', 'detail': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503
    # Expect one binding with 'c'
    try:
        count_str = res[0].get('c')
        count = int(count_str)
    except Exception:
        count = None
    return jsonify({'status': 'ok', 'triples': count}), 200


@app.route('/ai/describe-maladie', methods=['POST'])
def ai_describe_maladie():
    """Try the new Hugging Face Inference Endpoints API"""
    body = request.get_json() or {}
    maladie = body.get('maladie')
    if not maladie:
        return jsonify({'error': "'maladie' is required"}), 400

    # Force French-only, concise output and avoid repeating the instruction
    prompt = (
        f"Répondez uniquement en français. En une seule phrase simple et claire, "
        f"expliquez la maladie '{maladie}' pour un patient, sans donner d'avis médical. "
        f"Ne répétez pas la consigne — fournissez uniquement la phrase de description."
    )

    try:
        # Prefer local model generation when available
        if MODEL_LOADED and model_pipeline is not None:
            try:
                print(f"🔄 Generating locally for: {maladie}")

                def extract_text_from_gen(gen_obj):
                    # Robustly extract a string from various pipeline return shapes
                    try:
                        if isinstance(gen_obj, list) and len(gen_obj) > 0:
                            first = gen_obj[0]
                            if isinstance(first, dict):
                                for k in ('generated_text', 'text', 'output_text'):
                                    v = first.get(k)
                                    if isinstance(v, str) and v.strip():
                                        return v.strip()
                                for v in first.values():
                                    if isinstance(v, str) and v.strip():
                                        return v.strip()
                            elif isinstance(first, str):
                                s = first.strip()
                                if s.startswith('[') or s.startswith('{'):
                                    try:
                                        parsed = ast.literal_eval(s)
                                        return extract_text_from_gen(parsed)
                                    except Exception:
                                        return s
                                return s

                        if isinstance(gen_obj, dict):
                            for k in ('generated_text', 'text', 'output_text'):
                                v = gen_obj.get(k)
                                if isinstance(v, str) and v.strip():
                                    return v.strip()
                            for v in gen_obj.values():
                                if isinstance(v, str) and v.strip():
                                    return v.strip()

                        if isinstance(gen_obj, str):
                            s = gen_obj.strip()
                            if s.startswith('[') or s.startswith('{'):
                                try:
                                    parsed = ast.literal_eval(s)
                                    return extract_text_from_gen(parsed)
                                except Exception:
                                    return s
                            return s
                    except Exception:
                        pass
                    return None

                def looks_like_echo_or_non_french(text):
                    if not text or not isinstance(text, str):
                        return True
                    low = text.lower()
                    # detect instruction echo in French
                    if 'explique' in low and 'pour un patient' in low:
                        return True
                    # detect English-like echo
                    if 'in a' in low and 'phrase' in low:
                        return True
                    try:
                        if prompt.strip().lower() in low:
                            return True
                    except Exception:
                        pass
                    english_hits = sum(1 for w in (' the ', ' and ', ' in ', ' for ', ' patient', 'explain', 'phrase') if w in low)
                    if english_hits >= 2:
                        return True
                    return False

                # First attempt: beam search deterministic generation
                gen = model_pipeline(
                    prompt,
                    max_new_tokens=80,
                    do_sample=False,
                    num_beams=4,
                    early_stopping=True
                )
                description = extract_text_from_gen(gen) or str(gen)

                # If output is trivial (too short or just punctuation) or looks like an echo/non-French,
                # perform multiple sampled generations and pick the best candidate.
                def is_trivial(txt: str) -> bool:
                    if not txt or not isinstance(txt, str):
                        return True
                    s = txt.strip()
                    if len(s) <= 3:
                        return True
                    # only punctuation
                    if all(ch in " .,!?:;-'\"" for ch in s):
                        return True
                    return False

                if is_trivial(description) or looks_like_echo_or_non_french(description):
                    print("⚠️ Trivial/echo/non-French output detected; sampling multiple candidates...")
                    # sample multiple sequences and choose the best non-echo French candidate
                    try:
                        candidates = model_pipeline(
                            prompt,
                            max_new_tokens=120,
                            do_sample=True,
                            temperature=0.7,
                            top_p=0.9,
                            num_return_sequences=3
                        )
                    except TypeError:
                        # some pipeline versions don't support num_return_sequences => call repeatedly
                        candidates = []
                        for _ in range(3):
                            try:
                                candidates.append(model_pipeline(
                                    prompt,
                                    max_new_tokens=120,
                                    do_sample=True,
                                    temperature=0.7,
                                    top_p=0.9
                                ))
                            except Exception as e:
                                print(f"   ❌ sampling attempt failed: {e}")

                    # flatten and extract
                    flat = []
                    if isinstance(candidates, list):
                        for item in candidates:
                            if isinstance(item, list):
                                flat.extend(item)
                            else:
                                flat.append(item)

                    extracted = [extract_text_from_gen(x) for x in flat]
                    # filter valid candidates
                    valid = [t for t in (extracted or []) if t and not looks_like_echo_or_non_french(t) and not is_trivial(t)]
                    # fallback: accept non-trivial regardless of language
                    if not valid:
                        valid = [t for t in (extracted or []) if t and not is_trivial(t)]

                    # choose the longest candidate (most informative)
                    if valid:
                        description = max(valid, key=lambda s: len(s))
                    else:
                        # fallback to original description (may be short)
                        description = (extracted[0] if extracted and extracted[0] else description)

                # Cleanup: strip list/dict markers and stray quotes
                if isinstance(description, str):
                    description = description.strip()
                    if description.startswith('[') and description.endswith(']'):
                        try:
                            parsed = ast.literal_eval(description)
                            description = extract_text_from_gen(parsed) or description
                        except Exception:
                            description = description.strip('[]')
                    description = description.strip(' "\'')

                # If still trivial after all attempts, try a final English fallback
                if is_trivial(description):
                    try:
                        print("⚠️ Local model still produced trivial output; trying English fallback generation...")
                        eng_prompt = f"In one simple sentence, explain the disease '{maladie}' for a patient."
                        eng_gen = model_pipeline(
                            eng_prompt,
                            max_new_tokens=80,
                            do_sample=True,
                            temperature=0.7,
                            top_p=0.9,
                            num_return_sequences=1
                        )
                        eng_desc = extract_text_from_gen(eng_gen)
                        if eng_desc and not is_trivial(eng_desc):
                            description = eng_desc
                    except Exception as e:
                        print(f"   ❌ English fallback failed: {e}")

                return jsonify({'description': description, 'source': 'local-model'})
            except Exception as e:
                print(f"❌ Local model generation failed: {e}")
                # fall through to remote attempts

        hf_token = config.HF_TOKEN
        if not hf_token or hf_token == "hf_your_token_here":
            return jsonify({'error': 'HF_TOKEN not configured'}), 500

        # Try different endpoint formats
        endpoints_to_try = [
            # Format 1: New router endpoint (from email)
            ("https://router.huggingface.co/hf-inference/google/flan-t5-small", "router"),
            
            # Format 2: Direct model endpoint
            ("https://huggingface.co/api/models/google/flan-t5-small", "direct"),
            
            # Format 3: Inference endpoint (might still work)
            ("https://api-inference.huggingface.co/models/google/flan-t5-small", "old-api"),
        ]
        
        headers = {
            "Authorization": f"Bearer {hf_token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 150,
                "temperature": 0.7
            }
        }
        
        for url, endpoint_type in endpoints_to_try:
            try:
                print(f"🔄 Trying {endpoint_type}: {url}")
                resp = requests.post(url, json=payload, headers=headers, timeout=30)
                
                print(f"   Status: {resp.status_code}")
                print(f"   Response: {resp.text[:200]}")
                
                if resp.status_code == 200:
                    result = resp.json()
                    print(f"✅ Success with {endpoint_type}!")
                    
                    # Parse response
                    description = None
                    if isinstance(result, list) and len(result) > 0:
                        description = result[0].get('generated_text', str(result[0]))
                    elif isinstance(result, dict):
                        description = result.get('generated_text', str(result))
                    else:
                        description = str(result)
                    
                    return jsonify({
                        'description': description,
                        'endpoint_used': endpoint_type
                    })
                    
            except Exception as e:
                print(f"   ❌ Failed: {e}")
                continue
        
        return jsonify({
            'error': 'All API endpoints returned 404. The Hugging Face Inference API may be fully deprecated.',
            'suggestion': 'Please use the local model solution instead.'
        }), 503
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/ai/classify-impact', methods=['POST'])
def ai_classify_impact():
    """Classify an impact name into one of: faible, moyen, élevé.

    Uses the local model when available, otherwise falls back to a keyword heuristic.
    Returns JSON: { niveau: 'faible'|'moyen'|'élevé', confidence: float, source: 'local'|'heuristic' }
    """
    body = request.get_json() or {}
    name = body.get('name')
    if not name or not str(name).strip():
        return jsonify({'error': "'name' is required"}), 400

    allowed = ['faible', 'moyen', 'élevé']

    def normalize_label(s: str):
        s2 = unidecode.unidecode(s.lower())
        if 'faibl' in s2:
            return 'faible'
        if 'moy' in s2:
            return 'moyen'
        if 'ele' in s2 or 'elev' in s2 or 'haut' in s2:
            return 'élevé'
        # try exact matches
        for a in allowed:
            if a in s2:
                return a
        return None

    # Try local model if loaded
    if MODEL_LOADED and model_pipeline is not None:
        try:
            prompt = (
                f"Classifie en français le niveau d'impact environnemental du terme suivant en une seule des trois valeurs: 'faible', 'moyen', 'élevé'.\n" 
                f"Retourne uniquement un mot (faible|moyen|élevé) et rien d'autre.\nImpact: {name}\nRéponse:"
            )

            gen = model_pipeline(prompt, max_new_tokens=10, do_sample=False)
            # extract text robustly
            suggested = None
            try:
                if isinstance(gen, list) and len(gen) > 0:
                    first = gen[0]
                    if isinstance(first, dict):
                        for k in ('generated_text', 'text', 'output_text'):
                            if k in first and isinstance(first[k], str):
                                suggested = first[k]
                                break
                    elif isinstance(first, str):
                        suggested = first
                elif isinstance(gen, dict):
                    for k in ('generated_text', 'text', 'output_text'):
                        if k in gen and isinstance(gen[k], str):
                            suggested = gen[k]
                            break
                elif isinstance(gen, str):
                    suggested = gen
            except Exception:
                suggested = None

            if suggested:
                lab = normalize_label(suggested)
                if lab:
                    return jsonify({'niveau': lab, 'confidence': 0.8, 'source': 'local'})
        except Exception as e:
            print(f"⚠️ Local classification failed: {e}")

    # Heuristic fallback using keywords
    low_kw = ['changement', 'mode de vie', 'naturelle', 'homéopathie', 'phytothérapie']
    med_kw = ['consommation', 'ressource', 'eau', 'matiere premiere', 'matièrespremieres', 'matierepremieres']
    high_kw = ['chimique', 'déchet', 'dechet', 'déchets', 'dechets', 'co2', 'émission', 'emission', 'pollu', 'toxique', 'energie', 'énergie']

    s = unidecode.unidecode(str(name).lower())
    score = {'faible': 0, 'moyen': 0, 'élevé': 0}
    for kw in low_kw:
        if kw in s:
            score['faible'] += 1
    for kw in med_kw:
        if kw in s:
            score['moyen'] += 1
    for kw in high_kw:
        if kw in s:
            score['élevé'] += 1

    # heuristique: pick highest score, tie-breaker default 'moyen'
    best = 'moyen'
    best_score = -1
    for k, v in score.items():
        if v > best_score:
            best = k
            best_score = v

    # if no keywords matched, fallback rules: if name contains 'co2' or 'émission' -> élevé
    if best_score == 0:
        if 'co2' in s or 'emission' in s or 'emiss' in s:
            best = 'élevé'
        else:
            # default to 'moyen'
            best = 'moyen'

    # compute a naive confidence
    conf = 0.6 + 0.1 * min(best_score, 3)
    return jsonify({'niveau': best, 'confidence': round(conf, 2), 'source': 'heuristic'})


def to_local_resource_name(text: str) -> str:
    """Convert a free-text impact name to a plausible local resource name used in the ontology.
    e.g. 'Déchets chimiques' -> 'DéchetsChimiques' (remove accents, capitalize words, remove non-alnum)
    """
    if not text:
        return ''
    s = unidecode.unidecode(text)
    # split on non word characters
    parts = re.split(r"[^A-Za-z0-9]+", s)
    cleaned = ''.join(p.capitalize() for p in parts if p)
    # Ensure it doesn't start with a digit
    if re.match(r'^[0-9]', cleaned):
        cleaned = 'I' + cleaned
    return cleaned


def question_to_sparql_impact(question: str):
    """Simple heuristic to convert a natural-language question into a SPARQL query
    focused on the ImpactEnvironnemental entity.

    Supported intents:
    - Ask for properties of a named impact: "Quel est le niveau d'impact pour 'Déchets chimiques'?"
      -> SELECT ?p ?o WHERE { untitled-ontology-5:DéchetsChimiques ?p ?o . }
    - List impacts by level: "Quels impacts ont un niveau élevé?" -> SELECT ?i ?niv WHERE { ?i a ImpactEnvironnemental . ?i niveauImpact "élevé" }
    - List all impacts: "Liste des impacts" -> SELECT ?i ?niv WHERE { ?i a ImpactEnvironnemental . OPTIONAL { ?i niveauImpact ?niv } }
    Returns a dict with keys: 'query' and 'intent'
    """
    if not question or not question.strip():
        return None

    q_norm = unidecode.unidecode(question.lower())

    # detect level words
    level = None
    for w in ('élevé', 'elevé', 'eleve', 'élevée', 'élevés', 'élevées', 'élev', 'haut', 'haute'):
        if w in q_norm:
            level = 'élevé'
            break
    for w in ('moyen', 'moyenne', 'moyens', 'moyennes'):
        if w in q_norm:
            level = 'moyen'
            break
    for w in ('faible', 'faibles'):
        if w in q_norm:
            level = 'faible'
            break

    # Normalize typographic quotes to straight quotes for robust matching
    q_clean = question.replace('“', '"').replace('”', '"').replace("‘", "'").replace("’", "'")

    # capture quoted phrase if provided (we normalized typographic quotes above)
    m = re.search(r"'([^']+)'|\"([^\"]+)\"", q_clean)
    impact_name = None
    if m:
        impact_name = m.group(1) or m.group(2)
    else:
        # Try common prepositions: 'pour X', 'de X', 'du X', 'des X'
        m2 = re.search(r"(?:pour|pour le|pour la|pour l'|de|du|des|d')\s+['\"]?([^'\"]+?)['\"]?(?:\?|\.|$)", q_clean, flags=re.IGNORECASE)
        if m2:
            impact_name = m2.group(1)
        else:
            # fallback: use spaCy named entities or noun chunks (prefer longer chunks)
            try:
                doc = nlp(q_clean)
                # prefer named entities (WORK_OF_ART, ORG, LOC, MISC)
                for ent in doc.ents:
                    impact_name = ent.text
                    break
                if not impact_name:
                    # choose the longest noun chunk that's not just 'impact' or 'niveau'
                    best_chunk = None
                    for chunk in doc.noun_chunks:
                        t = chunk.text.strip()
                        if t.lower() in ('impact', "niveau", "niveau d'impact", "niveau d impact"):
                            continue
                        if not best_chunk or len(t) > len(best_chunk):
                            best_chunk = t
                    impact_name = best_chunk
            except Exception:
                impact_name = None

    # clean extracted name
    if impact_name:
        impact_name = impact_name.strip().strip('"').strip("'")
        # remove surrounding prepositions/articles if present
        impact_name = re.sub(r'^(le|la|les|l\'|l\"|un|une|des|du|de|pour)\s+', '', impact_name, flags=re.IGNORECASE).strip()
        # remove generic words that can leak into extraction (e.g. 'impact', 'niveau', 'pour')
        toks = re.findall(r"\w+", impact_name, flags=re.UNICODE)
        stopwords = {'impact', 'impacts', 'niveau', 'niveaudimpact', 'niveau', 'pour', 'quel', 'quelle', 'est', 'le', 'la', 'les', 'du', 'de', 'des', 'a', 'à'}
        filtered = [t for t in toks if t.lower() not in stopwords]
        if filtered:
            impact_name = ' '.join(filtered)
        else:
            # if nothing meaningful remains, discard the extracted name
            impact_name = None

    # If impact name extracted -> try to resolve to a resource
    if impact_name:
        # two candidate local names: unidecoded and preserved (keep accents)
        local = to_local_resource_name(impact_name)
        parts = re.split(r"[^A-Za-zÀ-ÖØ-öø-ÿ0-9]+", impact_name)
        preserved = ''.join(p.capitalize() for p in parts if p)

        # Try ASK for preserved then unidecoded
        chosen = None
        try:
            ask_q_pres = f"{PREFIX}\nASK WHERE {{ untitled-ontology-5:{preserved} ?p ?o . }}"
            if ask_fuseki(ask_q_pres):
                chosen = preserved
            else:
                ask_q_local = f"{PREFIX}\nASK WHERE {{ untitled-ontology-5:{local} ?p ?o . }}"
                if ask_fuseki(ask_q_local):
                    chosen = local
        except Exception:
            chosen = None

        # If still not found, fetch all impacts and try to match by unaccented substring
        if not chosen:
            try:
                list_q = f"{PREFIX}\nSELECT ?i WHERE {{ ?i a untitled-ontology-5:ImpactEnvironnemental . }}"
                all_impacts = query_fuseki(list_q) or []
                target_norm = unidecode.unidecode(impact_name).lower()
                for b in all_impacts:
                    uri = b.get('i')
                    name = uri.split('#')[-1] if '#' in uri else uri.split('/')[-1]
                    if unidecode.unidecode(name).lower().find(target_norm) != -1:
                        chosen = name
                        break
            except Exception:
                chosen = None

        # If still not found as an individual, try matching as an OWL class (subClassOf ImpactEnvironnemental)
        # This covers cases where impacts are modeled as classes rather than individuals.
        if not chosen:
            try:
                classes = find_impact_classes_matching(impact_name)
                if classes:
                    # Build a SPARQL that lists instances (individuals) of the matched classes
                    # and their niveauImpact when available. Use the first matched class for now.
                    cls = classes[0].get('class')
                    # cls is a local name; construct query that finds individuals of that class
                    sparql_q = f"{PREFIX}\nSELECT ?i ?niv ?label WHERE {{ ?i a untitled-ontology-5:{cls} . OPTIONAL {{ ?i untitled-ontology-5:niveauImpact ?niv }} OPTIONAL {{ ?i rdfs:label ?label }} }} LIMIT 200"
                    return {'intent': 'class_match', 'query': sparql_q, 'resource': impact_name, 'class': cls}
            except Exception:
                pass

        if chosen:
            sparql_q = f"{PREFIX}\nSELECT ?p ?o WHERE {{ untitled-ontology-5:{chosen} ?p ?o . }}"
        else:
            # fallback: try matching rdfs:label (human-readable labels) or URI substring
            # Many datasets store readable names in rdfs:label; prefer that over matching URIs.
            safe = impact_name.replace('"', '\\"')
            sparql_q = f"{PREFIX}\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\nSELECT ?i ?niv ?label WHERE {{ ?i a untitled-ontology-5:ImpactEnvironnemental . OPTIONAL {{ ?i untitled-ontology-5:niveauImpact ?niv }} OPTIONAL {{ ?i rdfs:label ?label }} FILTER( regex(str(?label), \"{safe}\", 'i') || regex(str(?i), \"{safe}\", 'i') ) }} LIMIT 50"

        return {'intent': 'get_properties', 'query': sparql_q, 'resource': impact_name}

    # If user asked for impacts filtered by level
    if level:
        sparql_q = f"{PREFIX}\nSELECT ?i ?niv WHERE {{ ?i a untitled-ontology-5:ImpactEnvironnemental . ?i untitled-ontology-5:niveauImpact \"{level}\" . }}"
        return {'intent': 'filter_by_level', 'query': sparql_q, 'level': level}

    # default: list all impacts with optional niveau
    sparql_q = f"{PREFIX}\nSELECT ?i ?niv WHERE {{ ?i a untitled-ontology-5:ImpactEnvironnemental . OPTIONAL {{ ?i untitled-ontology-5:niveauImpact ?niv }} }}"
    return {'intent': 'list_all', 'query': sparql_q}


def question_to_sparql_environnement(question: str):
    """Heuristique pour convertir une question NL en SPARQL centrée sur la classe Environnement

    Intents supportés:
    - get_properties: propriétés d'un environnement nommé -> SELECT ?p ?o WHERE { untitled-ontology-5:Env ?p ?o }
    - find_env_by_impact: rechercher l'environnement lié à un impact donné -> SELECT ?env ?imp ?niv WHERE { ?env a :Environnement . ?env :aPourImpact untitled-ontology-5:ImpactX . OPTIONAL { untitled-ontology-5:ImpactX :niveauImpact ?niv } }
    - list_all: lister tous les environnements et leurs impacts (optionnellement niveau)
    """
    if not question or not question.strip():
        return None

    q_clean = question.strip()
    q_norm = unidecode.unidecode(q_clean.lower())

    # Try to capture quoted phrase as environment name or impact name
    m = re.search(r"'([^']+)'|\"([^\"]+)\"", q_clean)
    candidate = None
    if m:
        candidate = m.group(1) or m.group(2)
    else:
        # spaCy fallback: named entity or noun chunk
        try:
            doc = nlp(q_clean)
            for ent in doc.ents:
                candidate = ent.text
                break
            if not candidate:
                for chunk in doc.noun_chunks:
                    t = chunk.text.strip()
                    # skip generic words
                    if t.lower() in ('environnement', 'impact', 'niveau'):
                        continue
                    candidate = t
                    break
        except Exception:
            candidate = None

    # If candidate extracted, decide whether it's an environment or an impact by checking existing individuals
    if candidate:
        # build two forms: preserved and unidecoded
        local_env = to_local_resource_name(candidate)
        parts = re.split(r"[^A-Za-zÀ-ÖØ-öø-ÿ0-9]+", candidate)
        preserved = ''.join(p.capitalize() for p in parts if p)

        # Check if candidate matches an Environment individual
        try:
            ask_env_pres = f"{PREFIX}\nASK WHERE {{ untitled-ontology-5:{preserved} a untitled-ontology-5:Environnement . }}"
            if ask_fuseki(ask_env_pres):
                sparql_q = f"{PREFIX}\nSELECT ?p ?o WHERE {{ untitled-ontology-5:{preserved} ?p ?o . }}"
                return {'intent': 'get_properties', 'query': sparql_q, 'resource': preserved}
            ask_env_local = f"{PREFIX}\nASK WHERE {{ untitled-ontology-5:{local_env} a untitled-ontology-5:Environnement . }}"
            if ask_fuseki(ask_env_local):
                sparql_q = f"{PREFIX}\nSELECT ?p ?o WHERE {{ untitled-ontology-5:{local_env} ?p ?o . }}"
                return {'intent': 'get_properties', 'query': sparql_q, 'resource': local_env}
        except Exception:
            pass

        # Otherwise, maybe the candidate is an Impact name -> find environment(s) that have aPourImpact that impact
        impact_local = to_local_resource_name(candidate)
        # try preserved impact id as well
        try:
            ask_imp_pres = f"{PREFIX}\nASK WHERE {{ untitled-ontology-5:{preserved} a untitled-ontology-5:ImpactEnvironnemental . }}"
            if ask_fuseki(ask_imp_pres):
                sparql_q = f"{PREFIX}\nSELECT ?env ?imp ?niv WHERE {{ ?env a untitled-ontology-5:Environnement . ?env untitled-ontology-5:aPourImpact untitled-ontology-5:{preserved} . OPTIONAL {{ untitled-ontology-5:{preserved} untitled-ontology-5:niveauImpact ?niv }} }}"
                return {'intent': 'find_env_by_impact', 'query': sparql_q, 'impact': preserved}
            ask_imp_local = f"{PREFIX}\nASK WHERE {{ untitled-ontology-5:{impact_local} a untitled-ontology-5:ImpactEnvironnemental . }}"
            if ask_fuseki(ask_imp_local):
                sparql_q = f"{PREFIX}\nSELECT ?env ?imp ?niv WHERE {{ ?env a untitled-ontology-5:Environnement . ?env untitled-ontology-5:aPourImpact untitled-ontology-5:{impact_local} . OPTIONAL {{ untitled-ontology-5:{impact_local} untitled-ontology-5:niveauImpact ?niv }} }}"
                return {'intent': 'find_env_by_impact', 'query': sparql_q, 'impact': impact_local}
        except Exception:
            pass

        # If not matched as an individual impact, try matching as an Impact class and
        # find environments that have impacts belonging to that class (or the class directly).
        try:
            cls_matches = find_impact_classes_matching(candidate)
            if cls_matches:
                cls = cls_matches[0].get('class')
                # Build a query that finds environments whose aPourImpact is either an instance of the class
                # or directly the class URI. Use UNION to cover both possibilities.
                sparql_q = f"{PREFIX}\nSELECT ?env ?imp ?niv ?ilab WHERE {{ ?env a untitled-ontology-5:Environnement . {{ ?env untitled-ontology-5:aPourImpact ?imp . ?imp a untitled-ontology-5:{cls} . OPTIONAL {{ ?imp untitled-ontology-5:niveauImpact ?niv }} OPTIONAL {{ ?imp rdfs:label ?ilab }} }} UNION {{ ?env untitled-ontology-5:aPourImpact untitled-ontology-5:{cls} . }} }} LIMIT 200"
                return {'intent': 'find_env_by_impact_class', 'query': sparql_q, 'impact_class': cls, 'resource': candidate}
        except Exception:
            pass

        # fallback: try substring matching on individuals of ImpactEnvironnemental to find a matching impact
        try:
            list_imp_q = f"{PREFIX}\nSELECT ?i WHERE {{ ?i a untitled-ontology-5:ImpactEnvironnemental . }}"
            imps = query_fuseki(list_imp_q) or []
            target = unidecode.unidecode(candidate).lower()
            for b in imps:
                uri = b.get('i')
                name = uri.split('#')[-1] if '#' in uri else uri.split('/')[-1]
                if unidecode.unidecode(name).lower().find(target) != -1:
                    sparql_q = f"{PREFIX}\nSELECT ?env ?imp ?niv WHERE {{ ?env a untitled-ontology-5:Environnement . ?env untitled-ontology-5:aPourImpact untitled-ontology-5:{name} . OPTIONAL {{ untitled-ontology-5:{name} untitled-ontology-5:niveauImpact ?niv }} }}"
                    return {'intent': 'find_env_by_impact', 'query': sparql_q, 'impact': name}
        except Exception:
            pass

    # default: list all environments with their impacts and optional niveaux
    sparql_q = f"{PREFIX}\nSELECT ?env ?imp ?niv WHERE {{ ?env a untitled-ontology-5:Environnement . OPTIONAL {{ ?env untitled-ontology-5:aPourImpact ?imp . OPTIONAL {{ ?imp untitled-ontology-5:niveauImpact ?niv }} }} }}"
    return {'intent': 'list_all', 'query': sparql_q}


def find_impact_classes_matching(term: str):
    """Return list of impact class local names that match the given term by label or local-name.
    This helps when impacts are modeled as OWL classes (subclasses of ImpactEnvironnemental) rather than individuals.
    """
    try:
        if not term:
            return []
        safe = term.replace('"', '\\"')
        q = f"{PREFIX}\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\nSELECT ?c ?label WHERE {{ ?c rdfs:subClassOf+ untitled-ontology-5:ImpactEnvironnemental . OPTIONAL {{ ?c rdfs:label ?label }} FILTER( regex(str(?label), \"{safe}\", 'i') || regex(str(?c), \"{safe}\", 'i') ) }} LIMIT 200"
        res = query_fuseki(q) or []
        out = []
        target_norm = unidecode.unidecode(term).lower()
        for b in res:
            uri = b.get('c')
            label = b.get('label') or ''
            name = uri.split('#')[-1] if uri and '#' in uri else (uri.split('/')[-1] if uri else '')
            # prefer label match, but keep name
            if label and unidecode.unidecode(label).lower().find(target_norm) != -1:
                out.append({'class': name, 'label': label})
            elif unidecode.unidecode(name).lower().find(target_norm) != -1:
                out.append({'class': name, 'label': label})
        return out
    except Exception as e:
        print('find_impact_classes_matching error', e)
        return []


def list_impacts_and_classes(limit: int = 500):
    """Return combined list of impact candidates: individuals and subclasses.
    Each entry: {'uri': ..., 'local': ..., 'label': ..., 'type': 'individual'|'class'}
    """
    out = []
    try:
        q_ind = f"{PREFIX}\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\nSELECT ?i ?label WHERE {{ ?i a untitled-ontology-5:ImpactEnvironnemental . OPTIONAL {{ ?i rdfs:label ?label }} }} LIMIT {limit}"
        inds = query_fuseki(q_ind) or []
        for b in inds:
            uri = b.get('i')
            label = b.get('label') or ''
            name = uri.split('#')[-1] if uri and '#' in uri else (uri.split('/')[-1] if uri else '')
            out.append({'uri': uri, 'local': name, 'label': label, 'type': 'individual'})

        q_cls = f"{PREFIX}\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\nSELECT ?c ?label WHERE {{ ?c rdfs:subClassOf+ untitled-ontology-5:ImpactEnvironnemental . OPTIONAL {{ ?c rdfs:label ?label }} }} LIMIT {limit}"
        clss = query_fuseki(q_cls) or []
        for b in clss:
            uri = b.get('c')
            label = b.get('label') or ''
            name = uri.split('#')[-1] if uri and '#' in uri else (uri.split('/')[-1] if uri else '')
            # avoid duplicate if same URI appears as individual earlier
            if not any(x['uri'] == uri for x in out):
                out.append({'uri': uri, 'local': name, 'label': label, 'type': 'class'})
    except Exception as e:
        print('list_impacts_and_classes error', e)
    return out


def choose_best_candidate(candidates, term: str, min_ratio: float = 0.55):
    """Return best matching candidate dict or None. Uses unidecode substring then similarity ratio fallback."""
    if not candidates or not term:
        return None
    term_norm = unidecode.unidecode(term).lower()
    # 1) exact substring in label or local
    for c in candidates:
        lab = (c.get('label') or '')
        if lab and term_norm in unidecode.unidecode(lab).lower():
            return c
    for c in candidates:
        loc = c.get('local') or ''
        if loc and term_norm in unidecode.unidecode(loc).lower():
            return c

    # 2) similarity fallback using difflib
    try:
        from difflib import SequenceMatcher
        best = None
        best_score = 0.0
        for c in candidates:
            cand = (c.get('label') or c.get('local') or '')
            if not cand:
                continue
            score = SequenceMatcher(None, term_norm, unidecode.unidecode(cand).lower()).ratio()
            if score > best_score:
                best_score = score
                best = c
        if best and best_score >= min_ratio:
            return best
    except Exception:
        pass

    return None


def find_environments_for_uri(uri: str):
    """Given an impact URI (individual or class), find environments linked via aPourImpact."""
    if not uri:
        return []
    try:
        # use direct triple matching with full URI
        if uri.startswith('http'):
            obj = f"<{uri}>"
        else:
            # assume local name
            obj = f"untitled-ontology-5:{uri}"
        q = f"{PREFIX}\nSELECT ?env ?imp ?niv WHERE {{ ?env a untitled-ontology-5:Environnement . ?env untitled-ontology-5:aPourImpact {obj} . OPTIONAL {{ {obj} untitled-ontology-5:niveauImpact ?niv }} OPTIONAL {{ {obj} rdfs:label ?ilab }} }} LIMIT 200"
        res = query_fuseki(q) or []
        return res
    except Exception as e:
        print('find_environments_for_uri error', e)
        return []


def question_to_sparql_environnement(question: str):
    """Heuristic converter for questions about Environnement entities.
    Supported intents:
    - Ask for properties of a named environment: "Quels sont les impacts pour 'Eau'?" -> SELECT ?p ?o WHERE { untitled-ontology-5:Eau ?p ?o }
    - List environments: "Liste des environnements" -> SELECT ?e WHERE { ?e a untitled-ontology-5:Environnement }
    - List impacts for an environment: "Quels impacts pour 'Eau'?" -> SELECT ?imp ?niv WHERE { untitled-ontology-5:Eau untitled-ontology-5:aPourImpact ?imp . OPTIONAL { ?imp untitled-ontology-5:niveauImpact ?niv } }
    Returns dict with keys: 'intent' and 'query' and optional 'resource'
    """
    if not question or not question.strip():
        return None

    q_clean = unidecode.unidecode(question)

    # find quoted name first
    m = re.search(r"'([^']+)'|\"([^\"]+)\"", question)
    env_name = None
    if m:
        env_name = m.group(1) or m.group(2)
    else:
        # try preposition patterns
        m2 = re.search(r"(?:pour|pour le|pour la|de|du|des|d')\s+['\"]?([^'\"]+?)['\"]?(?:\?|\.|$)", question, flags=re.IGNORECASE)
        if m2:
            env_name = m2.group(1)
        else:
            # spaCy fallback: named entity or noun chunk
            try:
                doc = nlp(question)
                for ent in doc.ents:
                    env_name = ent.text
                    break
                if not env_name:
                    for chunk in doc.noun_chunks:
                        txt = chunk.text.strip()
                        if txt.lower() not in ('impact', 'impacts', 'environnement'):
                            env_name = txt
                            break
            except Exception:
                env_name = None

    # If env name extracted, try to resolve to resource
    if env_name:
        env_name = env_name.strip().strip('"').strip("'")
        local = to_local_resource_name(env_name)
        # try preserved capitalization
        parts = re.split(r"[^A-Za-zÀ-ÖØ-öø-ÿ0-9]+", env_name)
        preserved = ''.join(p.capitalize() for p in parts if p)

        chosen = None
        try:
            ask_pres = f"{PREFIX}\nASK WHERE {{ untitled-ontology-5:{preserved} ?p ?o . }}"
            if ask_fuseki(ask_pres):
                chosen = preserved
            else:
                ask_local = f"{PREFIX}\nASK WHERE {{ untitled-ontology-5:{local} ?p ?o . }}"
                if ask_fuseki(ask_local):
                    chosen = local
        except Exception:
            chosen = None

        # if found chosen, return its properties
        if chosen:
            spars = f"{PREFIX}\nSELECT ?p ?o WHERE {{ untitled-ontology-5:{chosen} ?p ?o . }}"
            return {'intent': 'get_properties', 'query': spars, 'resource': chosen}

    # if not found, try to match against labels or impact labels instead of the URI
    # Many datasets store human-readable names in rdfs:label — search those first.
    safe = env_name.replace('"', '\\"')
    sparql_q = f"{PREFIX}\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\nSELECT ?e ?imp ?niv ?elab ?ilab WHERE {{ ?e a untitled-ontology-5:Environnement . OPTIONAL {{ ?e untitled-ontology-5:aPourImpact ?imp . OPTIONAL {{ ?imp untitled-ontology-5:niveauImpact ?niv }} }} OPTIONAL {{ ?e rdfs:label ?elab }} OPTIONAL {{ ?imp rdfs:label ?ilab }} FILTER( regex(str(?elab), \"{safe}\", 'i') || regex(str(?ilab), \"{safe}\", 'i') || regex(str(?e), \"{safe}\", 'i') || regex(str(?imp), \"{safe}\", 'i') ) }} LIMIT 50"
    return {'intent': 'filter_by_env', 'query': sparql_q, 'resource': env_name}

    # default: list all environments
    sparql_q = f"{PREFIX}\nSELECT ?e WHERE {{ ?e a untitled-ontology-5:Environnement . }}"
    return {'intent': 'list_all', 'query': sparql_q}


@app.route('/ask/impact', methods=['POST'])
def ask_impact():
    """Endpoint: POST /ask/impact
    Body: { "question": "..." }
    Returns: { question, SPARQL, intent, response }
    """
    data = request.get_json() or {}
    question = data.get('question')
    if not question or not str(question).strip():
        return jsonify({'error': "Le champ 'question' est requis."}), 400

    sparql_entry = question_to_sparql_impact(question)
    if not sparql_entry:
        return jsonify({'error': "Impossible de traiter la question."}), 400

    q = sparql_entry['query']
    res = query_fuseki(q)
    if res is None:
        return jsonify({'error': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503

    # If initial query returned no results, try a Python-side fallback using rdfs:label and accent-insensitive matching
    if (not res or len(res) == 0) and sparql_entry.get('resource'):
        try:
            target = sparql_entry.get('resource')
            target_norm = unidecode.unidecode(str(target)).lower()
            # fetch all impacts with optional rdfs:label
            list_q = f"{PREFIX}\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\nSELECT ?i ?label WHERE {{ ?i a untitled-ontology-5:ImpactEnvironnemental . OPTIONAL {{ ?i rdfs:label ?label }} }} LIMIT 500"
            items = query_fuseki(list_q) or []
            matched = None
            for b in items:
                uri = b.get('i')
                label = b.get('label') or ''
                name = uri.split('#')[-1] if uri and '#' in uri else (uri.split('/')[-1] if uri else '')
                cand = label if label else name
                if cand:
                    if unidecode.unidecode(cand).lower().find(target_norm) != -1:
                        matched = name
                        break
            if matched:
                # query properties of the matched resource
                q2 = f"{PREFIX}\nSELECT ?p ?o WHERE {{ untitled-ontology-5:{matched} ?p ?o . }}"
                res2 = query_fuseki(q2)
                if res2 is not None and len(res2) > 0:
                    res = res2
                    q = q2
        except Exception:
            pass

    # Additional fuzzy/candidate fallback: sometimes the user's phrase matches a class or a slightly different label.
    # Use the combined list (individuals + subclasses) and pick the best candidate then query it.
    if (not res or len(res) == 0) and sparql_entry.get('resource'):
        try:
            candidates = list_impacts_and_classes(limit=800)
            best = choose_best_candidate(candidates, sparql_entry.get('resource'))
            if best:
                if best.get('type') == 'individual':
                    matched = best.get('local')
                    q2 = f"{PREFIX}\nSELECT ?p ?o WHERE {{ untitled-ontology-5:{matched} ?p ?o . }}"
                    res2 = query_fuseki(q2)
                    if res2:
                        res = res2
                        q = q2
                else:
                    # matched is a class name
                    cls = best.get('local')
                    q2 = f"{PREFIX}\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\nSELECT ?i ?niv ?label WHERE {{ ?i a untitled-ontology-5:{cls} . OPTIONAL {{ ?i untitled-ontology-5:niveauImpact ?niv }} OPTIONAL {{ ?i rdfs:label ?label }} }} LIMIT 200"
                    res2 = query_fuseki(q2)
                    if res2:
                        res = res2
                        q = q2
        except Exception:
            pass

    # If still empty, try class-level fallback: maybe impacts are represented as classes (subClassOf ImpactEnvironnemental)
    if (not res or len(res) == 0) and sparql_entry.get('resource'):
        try:
            classes = find_impact_classes_matching(sparql_entry.get('resource'))
            if classes:
                # return the matched classes as a friendly result
                res = []
                for c in classes:
                    res.append({'class': c.get('class'), 'label': c.get('label', '')})
                # set q to a descriptive placeholder
                q = f"# Matched impact classes for '{sparql_entry.get('resource')}'"
        except Exception:
            pass

    # Convert any URI values in the result to readable local names (avoid returning full links)
    def uri_to_readable(val: str) -> str:
        if not isinstance(val, str):
            return val
        if val.startswith('http'):
            name = val.split('#')[-1] if '#' in val else val.split('/')[-1]
            name = name.replace('_', ' ')
            name = re.sub(r'(?<=[a-zÀ-ÿ])(?=[A-Z])', ' ', name)
            return name
        return val

    readable = []
    try:
        for row in (res or []):
            new_row = {}
            for k, v in row.items():
                new_row[k] = uri_to_readable(v)
            readable.append(new_row)
    except Exception:
        readable = res if res else []

    # If response contains class matches (from fallback), format them specially
    if readable and isinstance(readable[0], dict) and 'class' in readable[0] and 'label' in readable[0]:
        # return classes as friendly list
        classes_out = [{'class': r.get('class'), 'label': r.get('label')} for r in readable]
        return jsonify({'question': question, 'intent': sparql_entry.get('intent'), 'SPARQL': q, 'response': classes_out})

    return jsonify({
        'question': question,
        'intent': sparql_entry.get('intent'),
        'SPARQL': q,
        'response': readable
    })
    

@app.route('/ask/environnement', methods=['POST'])
def ask_environnement():
    """Endpoint: POST /ask/environnement
    Body: { "question": "..." }
    Returns: { question, SPARQL, intent, response }
    Similar behavior to /ask/impact but targeted to Environnement entities and their aPourImpact relations.
    """
    data = request.get_json() or {}
    question = data.get('question')
    if not question or not str(question).strip():
        return jsonify({'error': "Le champ 'question' est requis."}), 400

    sparql_entry = question_to_sparql_environnement(question)
    if not sparql_entry:
        return jsonify({'error': "Impossible de traiter la question."}), 400

    q = sparql_entry['query']
    res = query_fuseki(q)
    if res is None:
        return jsonify({'error': f'Cannot reach Fuseki at {FUSEKI_ENDPOINT}'}), 503

    def uri_to_readable(val: str) -> str:
        if not isinstance(val, str):
            return val
        if val.startswith('http'):
            name = val.split('#')[-1] if '#' in val else val.split('/')[-1]
            name = name.replace('_', ' ')
            name = re.sub(r'(?<=[a-zÀ-ÿ])(?=[A-Z])', ' ', name)
            return name
        return val

    readable = []
    try:
        for row in (res or []):
            new_row = {}
            for k, v in row.items():
                new_row[k] = uri_to_readable(v)
            readable.append(new_row)
    except Exception:
        readable = res if res else []

    # Generate a short human-friendly answer when possible
    answer = None
    try:
        if sparql_entry.get('intent') == 'filter_by_env' and readable:
            # try to summarize impacts and niveaux
            lines = []
            for r in readable:
                env = r.get('e') or sparql_entry.get('resource')
                imp = r.get('imp')
                niv = r.get('niv')
                if imp and niv:
                    lines.append(f"L'environnement {env} a l'impact {imp} avec niveau: {niv}.")
                elif imp:
                    lines.append(f"L'environnement {env} a l'impact {imp}.")
            if lines:
                answer = ' '.join(lines)
        elif sparql_entry.get('intent') == 'get_properties' and readable:
            # list properties
            subj = sparql_entry.get('resource')
            props = []
            for r in readable:
                p = r.get('p')
                o = r.get('o')
                props.append(f"{p}: {o}")
            if props:
                answer = f"Propriétés de {subj}: " + '; '.join(props)
        elif sparql_entry.get('intent') == 'list_all':
            names = [uri_to_readable(r.get('e')) for r in (res or []) if r.get('e')]
            if names:
                answer = 'Environnements: ' + ', '.join(names)
    except Exception:
        answer = None

    out = {
        'question': question,
        'intent': sparql_entry.get('intent'),
        'SPARQL': q,
        'response': readable
    }
    if answer:
        out['answer'] = answer

    # If empty response and resource/impact provided, try a fuzzy candidate -> find environments for that candidate
    if (not readable or len(readable) == 0) and sparql_entry.get('resource'):
        try:
            # try to find a best impact candidate (individual or class)
            candidates = list_impacts_and_classes(limit=800)
            best = choose_best_candidate(candidates, sparql_entry.get('resource'))
            if best:
                # If we matched an individual or class, ask Fuseki for environments linked via aPourImpact
                uri = best.get('uri')
                local = best.get('local')
                envs = find_environments_for_uri(uri or local)
                if envs:
                    readable = []
                    for row in envs:
                        new_row = {}
                        for k, v in row.items():
                            new_row[k] = uri_to_readable(v)
                        readable.append(new_row)
                    out['SPARQL'] = f"# fuzzy-matched environments for '{best.get('local') or sparql_entry.get('resource')}'"
                    out['response'] = readable
                    return jsonify(out)
        except Exception:
            pass

    # fallback: try class-level fallback for impacts (if still nothing)
    if (not readable or len(readable) == 0) and sparql_entry.get('resource'):
        try:
            classes = find_impact_classes_matching(sparql_entry.get('resource'))
            if classes:
                return jsonify({'question': question, 'intent': 'class_fallback', 'SPARQL': '# class-level fallback', 'response': classes})
        except Exception:
            pass

    # If there are no Environnement individuals in the dataset at all, inform the user and
    # return a helpful list of known impacts instead (so the user sees data and can seed environments).
    try:
        check_env_q = f"{PREFIX}\nASK WHERE {{ ?e a untitled-ontology-5:Environnement . }}"
        has_env = ask_fuseki(check_env_q)
        if not has_env:
            # fetch impacts as a helpful fallback
            imp_q = f"{PREFIX}\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\nSELECT ?i ?niv ?label WHERE {{ ?i a untitled-ontology-5:ImpactEnvironnemental . OPTIONAL {{ ?i untitled-ontology-5:niveauImpact ?niv }} OPTIONAL {{ ?i rdfs:label ?label }} }} LIMIT 200"
            imps = query_fuseki(imp_q) or []
            imp_readable = []
            for b in imps:
                name = b.get('i')
                lab = b.get('label') or ''
                niv = b.get('niv') or ''
                # shorten URI
                short = name.split('#')[-1] if name and '#' in name else (name.split('/')[-1] if name else name)
                imp_readable.append({'impact': short, 'label': lab, 'niveau': niv})
            return jsonify({'question': question, 'intent': 'no_environment_data', 'message': "Aucun individu de type Environnement trouvé dans la dataset. Voici la liste des impacts connus.\nChargez des individus Environnement et liez-les via la propriété 'aPourImpact' pour que la recherche d'environnement fonctionne.", 'impacts': imp_readable})
    except Exception:
        pass

    return jsonify(out)

@app.route('/ai/test-new-endpoint', methods=['GET'])
def test_new_endpoint():
    """Test new HF endpoint"""
    try:
        hf_token = config.HF_TOKEN
        model = "google/flan-t5-small"
        
        # Test with new endpoint
        api_url = f"https://router.huggingface.co/hf-inference/{model}"
        headers = {"Authorization": f"Bearer {hf_token}", "Content-Type": "application/json"}
        payload = {"inputs": "Translate to French: Hello, how are you?"}
        
        resp = requests.post(api_url, json=payload, headers=headers, timeout=30)
        
        return jsonify({
            'status_code': resp.status_code,
            'endpoint': api_url,
            'response': resp.json() if resp.status_code == 200 else resp.text,
            'success': resp.status_code == 200
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/ai/question-to-sparql', methods=['POST'])
def ai_question_to_sparql():
    """AI-style helper that analyzes a natural language question and returns:
    - extracted entity (if any), relation candidate, question type (who/what/where/etc.)
    - one or more SPARQL queries constructed heuristically
    - execution result for the chosen query (if Fuseki reachable)

    Body: { "question": "..." }
    """
    data = request.get_json() or {}
    question = (data.get('question') or '').strip()
    if not question:
        return jsonify({'error': "Le champ 'question' est requis."}), 400

    q_lower = question.lower()
    # question type
    qtype = 'unknown'
    if q_lower.startswith('qui'):
        qtype = 'who'
    elif q_lower.startswith('quoi') or q_lower.startswith("quel") or q_lower.startswith("quelle"):
        qtype = 'what'
    elif q_lower.startswith('où') or q_lower.startswith('ou'):
        qtype = 'where'
    elif q_lower.startswith('quand'):
        qtype = 'when'
    elif q_lower.startswith('combien') or q_lower.startswith('quel est le nombre'):
        qtype = 'how_many'

    # extract quoted entity first (handle typographic quotes)
    m = re.search(r"['\u2018\u2019]([^'\u2018\u2019]+)['\u2018\u2019]|\"([^\"]+)\"", question)
    entity_text = None
    if m:
        entity_text = m.group(1) or m.group(2)
    else:
        # try patterns like "du livre X", "de la ville X", "du film X" etc.
        m2 = re.search(r"(?:du|de la|de l'|de|pour|sur|à)\s+['\"]?([^'\"]+?)['\"]?(?:\?|\.|$)", question, flags=re.IGNORECASE)
        if m2:
            entity_text = m2.group(1)
        else:
            # spaCy fallback: named entity or noun chunk
            try:
                doc = nlp(question)
                for ent in doc.ents:
                    entity_text = ent.text
                    break
                if not entity_text:
                    for chunk in doc.noun_chunks:
                        # skip short generic nouns at start (ex: 'le niveau')
                        if len(chunk.text.split()) >= 1:
                            entity_text = chunk.text
                            break
            except Exception:
                entity_text = None

    # relation candidate: find meaningful noun/lemma excluding the entity words and question words
    relation = None
    try:
        doc = nlp(question)
        candidate_nouns = [tok.lemma_ for tok in doc if tok.pos_ in ('NOUN', 'PROPN')]
        # remove tokens that belong to the entity_text
        if entity_text:
            ent_tokens = set([t.lower() for t in re.findall(r"\w+", entity_text)])
            candidate_nouns = [n for n in candidate_nouns if n.lower() not in ent_tokens and n.lower() not in ('niveau','impact','impacts')]
        if candidate_nouns:
            relation = candidate_nouns[0]
    except Exception:
        relation = None

    # build candidate SPARQL queries
    candidates = []
    # prefer exact resource lookup if entity present
    if entity_text:
        local = to_local_resource_name(entity_text)
        # candidate 1: resource-based
        q1 = f"{PREFIX}\nSELECT ?p ?o WHERE {{ untitled-ontology-5:{local} ?p ?o . }}"
        candidates.append({'type': 'resource', 'label': local, 'sparql': q1})
        # candidate 2: regex-based search on subject/object strings
        safe_entity = re.escape(entity_text)
        q2 = f"{PREFIX}\nSELECT ?s ?p ?o WHERE {{ ?s ?p ?o . FILTER(regex(str(?s), \"{safe_entity}\", 'i') || regex(str(?o), \"{safe_entity}\", 'i')) }} LIMIT 50"
        candidates.append({'type': 'regex', 'label': entity_text, 'sparql': q2})
    elif relation:
        # try to interpret relation as a property name
        prop = to_local_resource_name(relation)
        q = f"{PREFIX}\nSELECT ?s ?o WHERE {{ ?s untitled-ontology-5:{prop} ?o . }} LIMIT 100"
        candidates.append({'type': 'property', 'label': prop, 'sparql': q})
    else:
        # fallback: list all impacts (domain-specific fallback)
        q = f"{PREFIX}\nSELECT ?i ?niv WHERE {{ ?i a untitled-ontology-5:ImpactEnvironnemental . OPTIONAL {{ ?i untitled-ontology-5:niveauImpact ?niv }} }} LIMIT 200"
        candidates.append({'type': 'list_impacts', 'label': 'ImpactEnvironnemental', 'sparql': q})

    # choose best candidate by checking existence with ASK when possible
    chosen = None
    chosen_res = None
    for c in candidates:
        # for resource/property types, try ASK existence for a quick win
        if c['type'] in ('resource', 'property'):
            ask_q = None
            if c['type'] == 'resource':
                ask_q = f"{PREFIX}\nASK WHERE {{ untitled-ontology-5:{c['label']} ?p ?o . }}"
            else:
                ask_q = f"{PREFIX}\nASK WHERE {{ ?s untitled-ontology-5:{c['label']} ?o . }} LIMIT 1"
            try:
                exists = ask_fuseki(ask_q)
                if exists:
                    chosen = c
                    break
            except Exception:
                pass
        # default: pick first candidate
        if not chosen:
            chosen = c

    # execute chosen sparql
    response = None
    if chosen:
        try:
            response = query_fuseki(chosen['sparql'])
        except Exception:
            response = None

    return jsonify({
        'question': question,
        'question_type': qtype,
        'entity': entity_text,
        'relation': relation,
        'candidates': [{'type': c['type'], 'label': c['label'], 'sparql': c['sparql']} for c in candidates],
        'chosen': {'type': chosen['type'], 'label': chosen['label'], 'sparql': chosen['sparql']} if chosen else None,
        'response': response if response is not None else []
    })
if __name__ == "__main__":
    app.run(debug=True)
