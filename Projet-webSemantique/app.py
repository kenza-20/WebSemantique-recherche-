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
        Je travaille avec une ontologie médicale qui a la structure suivante:
        - Les patients ont les propriétés: aNom, aEmail, aGroupeSanguin, âgePatient, aPoids, aTaille, aSexe, aTéléphone, souffreDe
        - Les patients connus sont: Ali, Lina, Said

        Exemple de requête SPARQL valide:
        PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
        SELECT ?aGroupeSanguin ?âgePatient WHERE {
          untitled-ontology-5:Ali untitled-ontology-5:aGroupeSanguin ?aGroupeSanguin .
          untitled-ontology-5:Ali untitled-ontology-5:âgePatient ?âgePatient .
        }

        Important:
        - Toujours préfixer les propriétés et les noms de patients avec 'untitled-ontology-5:'
        - Utiliser des points '.' à la fin de chaque triplet
        - Pas d'opérateurs '||' dans les requêtes
        - Une ligne par triplet

        Génère une requête SPARQL pour répondre à la question. Retourne uniquement la requête SPARQL.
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

    return q

# --------------------- Génération SPARQL multi-patients/propriétés ---------------------
def question_to_sparql(question: str):
    """
    Convertit une question en requêtes SPARQL multi-patients / multi-propriétés.
    Gère les cas où une seule propriété concerne plusieurs patients.
    """
    if not question.strip():
        return None

    q_norm = question.lower()

    # 1️⃣ Détection des patients
    known_names = ["lina", "ali", "said"]
    patients_positions = {}
    for name in known_names:
        pos = q_norm.find(name)
        if pos != -1:
            patients_positions[name.capitalize()] = pos

    # Si aucun patient trouvé, utiliser spaCy
    if not patients_positions:
        doc = nlp(question)
        for ent in doc.ents:
            if ent.label_ == "PER":
                patients_positions[ent.text.strip().capitalize()] = q_norm.find(ent.text.lower())

    if not patients_positions:
        return None

    # 2️⃣ Détection des propriétés (avec leur position)
    detected_props_positions = []
    for prop, keywords in PROPERTY_MAP.items():
        for keyword in keywords:
            for match in re.finditer(re.escape(keyword), q_norm):
                detected_props_positions.append({
                    "prop": prop,
                    "pos": match.start()
                })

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


def ask_fuseki(sparql_query: str):
    """
    Execute an ASK query against Fuseki and return True/False or None on error.
    """
    try:
        fuseki = SPARQLWrapper(FUSEKI_ENDPOINT)
        fuseki.setQuery(sparql_query)
        fuseki.setReturnFormat(JSON)
        res = fuseki.query().convert()
        # ASK responses are returned as { 'boolean': true/false }
        if isinstance(res, dict) and 'boolean' in res:
            return bool(res['boolean'])
        return None
    except Exception as e:
        print(f"❌ ask_fuseki error: {e}")
        return None


def update_fuseki(sparql_update: str):
    """
    Execute a SPARQL UPDATE (INSERT/DELETE) against Fuseki.
    Returns True on success, False on failure.
    """
    try:
        # Fuseki typically exposes an /update endpoint for updates
        update_endpoint = FUSEKI_ENDPOINT.replace('/sparql', '/update')
        # POST form param 'update' is accepted by Fuseki
        resp = requests.post(update_endpoint, data={'update': sparql_update}, timeout=10)
        if resp.status_code in (200, 204):
            return True
        print(f"❌ update_fuseki failed ({resp.status_code}): {resp.text}")
        # Some Fuseki setups may still return 200 with textual body; treat 200 as success above
        return False
    except Exception as e:
        print(f"❌ update_fuseki error: {e}")
        return False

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

        if chosen:
            sparql_q = f"{PREFIX}\nSELECT ?p ?o WHERE {{ untitled-ontology-5:{chosen} ?p ?o . }}"
        else:
            # fallback: regex match on URI strings to find candidate individuals
            # avoid using re.escape (it inserts backslashes before spaces and other chars
            # which break SPARQL). Only escape double quotes for safe embedding.
            safe = unidecode.unidecode(impact_name)
            safe = safe.replace('"', '\\"')
            # perform a case-insensitive regex on the URI string
            sparql_q = f"{PREFIX}\nSELECT ?i ?niv WHERE {{ ?i a untitled-ontology-5:ImpactEnvironnemental . OPTIONAL {{ ?i untitled-ontology-5:niveauImpact ?niv }} FILTER(regex(str(?i), \"{safe}\", 'i')) }} LIMIT 50"

        return {'intent': 'get_properties', 'query': sparql_q, 'resource': impact_name}

    # If user asked for impacts filtered by level
    if level:
        sparql_q = f"{PREFIX}\nSELECT ?i ?niv WHERE {{ ?i a untitled-ontology-5:ImpactEnvironnemental . ?i untitled-ontology-5:niveauImpact \"{level}\" . }}"
        return {'intent': 'filter_by_level', 'query': sparql_q, 'level': level}

    # default: list all impacts with optional niveau
    sparql_q = f"{PREFIX}\nSELECT ?i ?niv WHERE {{ ?i a untitled-ontology-5:ImpactEnvironnemental . OPTIONAL {{ ?i untitled-ontology-5:niveauImpact ?niv }} }}"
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

    return jsonify({
        'question': question,
        'intent': sparql_entry.get('intent'),
        'SPARQL': q,
        'response': readable
    })
    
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
