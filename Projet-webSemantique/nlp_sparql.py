import spacy
import unidecode
import re

# Charger le modèle SpaCy français
nlp = spacy.load("fr_core_news_md")

# Dictionnaire de correspondance entre mots-clés et propriétés RDF
PROPERTY_MAP = {
    "aNom": ["nom", "prénom"],
    "aEmail": ["email", "courriel"],
    "aGroupeSanguin": ["groupe sanguin", "blood type"],
    "âgePatient": ["âge", "anniversaire", "date de naissance"],
    "aPoids": ["poids", "masse"],
    "aTaille": ["taille", "grandeur"],
    "aSexe": ["sexe", "genre"],
    "aTéléphone": ["téléphone", "portable", "numéro"],
    "souffreDe": ["souffre", "maladie", "atteint de", "condition"]
}

PREFIX = "PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>"

def question_to_sparql(question: str):
    """
    Convertit une question en français en une ou plusieurs requêtes SPARQL.
    Gère plusieurs patients et plusieurs propriétés à la fois.
    """
    if not question.strip():
        return None

    # Normaliser la question
    q_norm = unidecode.unidecode(question.lower())

    # Extraire les entités de type personne avec spaCy
    doc = nlp(question)
    patients = [ent.text.strip().capitalize().replace(" ", "_") for ent in doc.ents if ent.label_ == "PER"]

    # Si spaCy n’en trouve pas, tenter de les capturer manuellement
    if not patients:
        matches = re.findall(r"(?:de|chez|pour)\s+([\w\s,et]+)", q_norm)
        for m in matches:
            noms = re.split(r"[,\set]+", m)
            noms = [n.strip().capitalize() for n in noms if n.strip()]
            patients.extend(noms)

    # Nettoyer les doublons
    patients = list(dict.fromkeys(patients))
    if not patients:
        patients = ["UnknownPatient"]

    # Déterminer les propriétés demandées
    detected_props = set()
    for prop, synonyms in PROPERTY_MAP.items():
        for syn in synonyms:
            if syn in q_norm:
                detected_props.add(prop)
                break

    if not detected_props:
        return None

    # Construire les requêtes SPARQL
    queries = []
    for patient in patients:
        # Sanitize variable names: remove accents and non-alphanumeric chars
        var_map = {}
        for prop in detected_props:
            # remove accents (é -> e) and keep letters/digits/underscore
            safe = unidecode.unidecode(prop)
            safe = re.sub(r"[^A-Za-z0-9_]", "", safe)
            # ensure it doesn't start with a digit
            if re.match(r"^[0-9]", safe):
                safe = "v_" + safe
            var_map[prop] = safe

        select_vars = " ".join(f"?{var_map[prop]}" for prop in detected_props)
        triple_patterns = "\n  ".join(
            f"untitled-ontology-5:{patient} untitled-ontology-5:{prop} ?{var_map[prop]} ." 
            for prop in detected_props
        )
        query = f"""
{PREFIX}
SELECT {select_vars} WHERE {{
  {triple_patterns}
}}
"""
        queries.append({"patient": patient, "query": query.strip()})

    return queries
