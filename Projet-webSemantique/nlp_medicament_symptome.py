"""
Module NLP pour la transformation de questions en langage naturel
vers des requêtes SPARQL pour Médicaments et Symptômes
"""
import spacy
import unidecode
import re

# Charger le modèle SpaCy français
nlp = spacy.load("fr_core_news_md")

# Préfixe pour les requêtes SPARQL
PREFIX = """PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>"""

# ============= MÉDICAMENTS =============

# Propriétés des médicaments
MEDICAMENT_PROPERTIES = {
    "aNomT": ["nom", "appelé", "s'appelle", "nommé", "comment", "qui est"],
    "dosage": ["dosage", "dose", "quantité", "posologie", "combien prendre"],
    "duréeTraitement": ["durée", "combien de temps", "pendant", "jours", "semaines", "combien de jours"],
    "traite": ["traite", "soigne", "guérit", "pour", "contre", "soulage", "aide contre", "efficace contre"],
    "aImpact": ["impact", "environnement", "écologique", "empreinte", "pollution", "vert"],
    "interagitAvec": ["interagit", "interagissent", "interaction", "réagit", "incompatible", "ne pas prendre avec"],
    "contreindiqueAvec": ["contre-indiqué", "contre-indique", "contreindiqueAvec", "déconseillé", "interdit", "ne pas utiliser avec"],
    "provoqueEffetSecondaire": ["provoque", "cause", "effet secondaire", "effet indésirable", "risque", "peut causer"],
    "prix": ["prix", "coût", "cout", "tarif", "combien", "combien coûte", "cher"],
    "fabricant": ["fabricant", "fabriqué", "fabrique", "laboratoire", "manufacturer", "qui fabrique"],
    "forme": ["forme", "type", "présentation", "galénique", "quelle forme"],
    "principeActif": ["principe actif", "substance", "actif", "composant", "molécule", "contient"],
    "remboursable": ["remboursable", "remboursé", "rembourse", "sécurité sociale", "sécu"],
    "prescriptionObligatoire": ["prescription", "ordonnance", "obligatoire", "prescrit", "avec ordonnance", "sans ordonnance"]
}

# Mots-clés pour détecter une recherche de médicament
MEDICAMENT_KEYWORDS = [
    "médicament", "medicament", "traitement", "remède", "remede",
    "paracétamol", "paracetamol", "insuline", "antibiotique",
    "comprimé", "comprime", "gélule", "gelule", "sirop",
    "ibuprofène", "ventoline", "amoxicilline", "doliprane", "metformine",
    "dosage", "dose", "posologie", "durée", "traitement"
]

# ============= SYMPTÔMES =============

# Propriétés des symptômes
SYMPTOME_PROPERTIES = {
    "aNomS": ["nom", "appelé", "s'appelle", "nommé", "quel symptôme", "symptôme"],
    "description": ["description", "quoi", "c'est quoi", "qu'est-ce que", "définition"],
    "intensité": ["intensité", "intensite", "gravité", "gravite", "fort", "faible", "sévérité", "severite"],
    "durée": ["durée", "duree", "combien de temps", "pendant", "long", "dure"],
    "fréquence": ["fréquence", "frequence", "souvent", "rare", "combien de fois", "récurrent"],
    "typeSymptome": ["type", "catégorie", "categorie", "genre", "sorte", "quel type"],
    "localisation": ["localisation", "où", "ou", "partie du corps", "situé", "zone"],
    "evolutionTypique": ["évolution", "evolution", "progression", "évolue comment", "développement"],
    "impactQualiteVie": ["impact", "qualité de vie", "qualite de vie", "handicapant", "gênant", "genant"],
    # Relations inverses
    "présente": ["présenté par", "ressenti par", "observé chez", "qui a", "qui souffre", "patient"],
    "aSymptôme": ["symptôme de", "indique", "signe de", "maladie", "provoqué par", "causé par"],
    # Relations directes (object properties)
    "indiquePresenceDe": ["indique", "signe de", "révèle", "revele", "suggère", "suggere"],
    "observéPar": ["observé par", "observe par", "vu par", "constaté par", "constate par"],
    "évaluéPar": ["évalué par", "evalue par", "analysé par", "analyse par", "diagnostiqué par"],
    "nécessiteExamen": ["nécessite", "necessite", "examen", "requiert", "demande"]
}

# Mots-clés pour détecter une recherche de symptôme
SYMPTOME_KEYWORDS = [
    "symptôme", "symptome", "signe", "manifestation",
    "fièvre", "fievre", "toux", "douleur", "fatigue",
    "maux", "mal", "souffre", "essoufflement", "nausées",
    "maux de tête", "douleur de gorge", "douleur thoracique"
]

# ============= PATIENTS =============

# Propriétés des patients
PATIENT_PROPERTIES = {
    "aNom": ["nom", "appelé", "s'appelle", "nommé", "comment s'appelle", "quel est le nom"],
    "idPatient": ["id", "identifiant", "numéro", "numero", "code patient"],
    "âgePatient": ["âge", "age", "quel âge", "combien d'années", "années"],
    "dateNaissance": ["date de naissance", "né le", "nee le", "quand est né", "date naissance"],
    "aSexe": ["sexe", "genre", "homme", "femme", "masculin", "féminin", "feminin"],
    "adressePatient": ["adresse", "habite", "domicile", "où habite", "ou habite", "résidence", "residence"],
    "telephonePatient": ["téléphone", "telephone", "tel", "numéro de téléphone", "numero de telephone", "contact"],
    "emailPatient": ["email", "mail", "courriel", "adresse email", "e-mail"],
    "numeroSecuriteSociale": ["numéro sécurité sociale", "numero securite sociale", "sécu", "secu", "numéro secu", "numero secu"],
    "groupeSanguin": ["groupe sanguin", "sang", "type sanguin", "rhésus", "rhesus"],
    "poids": ["poids", "combien pèse", "combien pese", "kilos", "kg"],
    "taille": ["taille", "mesure", "combien mesure", "mètres", "metres", "cm"],
    "allergies": ["allergies", "allergie", "allergique", "allergique à", "allergique a", "réaction", "reaction"],
    "antecedentsMedicaux": ["antécédents", "antecedents", "antécédents médicaux", "antecedents medicaux", "historique", "passé médical", "passe medical"],
    "traitementEnCours": ["traitement", "traitement en cours", "prend", "médicament", "medicament", "suit un traitement"],
    # Relations
    "présente": ["présente", "a", "ressent", "souffre", "symptôme", "symptome"],
    "souffreDe": ["souffre de", "a", "atteint de", "malade de", "diagnostiqué avec", "diagnostique avec"]
}

# Mots-clés pour détecter une recherche de patient
PATIENT_KEYWORDS = [
    "patient", "patients", "personne", "personnes",
    "ali", "fatma", "ahmed", "said", "lina",
    "qui", "quel patient", "quelle personne"
]

# ============= ORGANES =============

# Propriétés des organes
ORGANE_PROPERTIES = {
    "nomOrgane": ["nom", "appelé", "s'appelle", "nommé"],
    "système": ["système", "appareil", "systeme"],
    "fonction": ["fonction", "rôle", "role", "utilité"],
    "localisation": ["localisation", "situé", "situe", "où", "position"],
    "poidsOrgane": ["poids", "masse"],
    "tailleApproximative": ["taille", "dimension", "grandeur"],
    "vascularisation": ["vascularisation", "vaisseaux", "artères"],
    "innervation": ["innervation", "nerfs"],
    "affectéPar": ["affecté par", "touché par", "malade"]
}

# Mots-clés pour détecter une recherche d'organe
ORGANE_KEYWORDS = [
    "organe", "organes", "coeur", "cœur", "poumons", "poumon",
    "foie", "cerveau", "rein", "estomac", "intestin",
    "cardiovasculaire", "respiratoire", "digestif", "nerveux"
]

# ============= EFFETS SECONDAIRES =============

# Propriétés des effets secondaires
EFFET_SECONDAIRE_PROPERTIES = {
    "nomEffet": ["nom", "appelé", "s'appelle", "nommé"],
    "description": ["description", "quoi", "c'est quoi"],
    "gravitéEffet": ["gravité", "gravite", "sévérité", "severite", "dangereux"],
    "fréquence": ["fréquence", "frequence", "souvent", "rare"],
    "délaiApparition": ["délai", "delai", "quand", "combien de temps"],
    "duréeTypique": ["durée", "duree", "combien de temps", "pendant"],
    "réversible": ["réversible", "reversible", "permanent"],
    "nécessiteArrêtTraitement": ["arrêt", "arret", "stopper", "arrêter"],
    "causéPar": ["causé par", "cause par", "dû à", "du a"],
    "affectePatient": ["affecte", "touche", "patient"],
    "peutConduireA": ["peut conduire", "mène à", "mene a", "provoque"]
}

# Mots-clés pour détecter une recherche d'effet secondaire
EFFET_SECONDAIRE_KEYWORDS = [
    "effet secondaire", "effet", "effets secondaires", "effets",
    "réaction", "reaction", "indésirable", "indesirable",
    "somnolence", "nausée", "nausee", "hypoglycémie", "hypoglycemie",
    "vomissement", "allergie", "éruption", "eruption"
]

# ============= MÉDECINS =============

# Propriétés des médecins
MEDECIN_PROPERTIES = {
    "nomMedecin": ["nom", "appelé", "s'appelle", "nommé", "de famille", "quel est le nom"],
    "prenomMedecin": ["prénom", "prenom", "comment s'appelle"],
    "idMedecin": ["id", "identifiant", "numéro", "numero", "code médecin", "code medecin"],
    "spécialité": ["spécialité", "specialite", "spécialiste", "specialiste", "domaine", "branche"],
    "numeroLicence": ["licence", "numéro licence", "numero licence", "numéro de licence", "numero de licence"],
    "numeroOrdre": ["ordre", "numéro ordre", "numero ordre", "numéro d'ordre", "numero d'ordre"],
    "annéesExpérience": ["expérience", "experience", "années", "annees", "combien d'années", "ancienneté", "anciennete"],
    "diplome": ["diplôme", "diplome", "formation", "études", "etudes", "qualification"],
    "universitéDiplome": ["université", "universite", "faculté", "faculte", "école", "ecole", "où a étudié", "ou a etudie"],
    "telephoneMedecin": ["téléphone", "telephone", "tel", "numéro", "numero", "contact", "joindre"],
    "emailMedecin": ["email", "mail", "courriel", "adresse email", "e-mail", "contacter"],
    "horairesConsultation": ["horaires", "heures", "disponibilité", "disponibilite", "quand consulte", "ouvert", "heures de consultation"],
    "tarifConsultation": ["tarif", "prix", "coût", "cout", "combien coûte", "combien coute", "cher"],
    "conventionné": ["conventionné", "conventionne", "secteur", "secteur 1", "secteur 2", "remboursé", "rembourse"],
    # Relations
    "soigne": ["soigne", "traite", "s'occupe de", "s'occupe", "patient", "qui soigne"],
    "diagnostique": ["diagnostique", "a diagnostiqué", "a diagnostique", "maladie", "diagnostic"],
    "prescrit": ["prescrit", "a prescrit", "ordonne", "médicament", "medicament", "traitement"]
}

# Mots-clés pour détecter une recherche de médecin
MEDECIN_KEYWORDS = [
    "médecin", "medecin", "docteur", "dr", "praticien",
    "généraliste", "generaliste", "cardiologue", "pneumologue",
    "dermatologue", "pédiatre", "pediatre", "neurologue",
    "endocrinologue", "chirurgien", "orl", "spécialiste", "specialiste"
]

# ============= CONSULTATIONS =============

# Propriétés des consultations
CONSULTATION_PROPERTIES = {
    "dateConsultation": ["date", "quand", "jour"],
    "heureDebut": ["heure", "horaire"],
    "dureeMinutes": ["durée", "duree", "combien de temps"],
    "motifConsultation": ["motif", "raison", "pourquoi"],
    "diagnosticPosé": ["diagnostic", "diagnostique", "posé", "pose"],
    "notesMedicales": ["notes", "observations"],
    "examenClinique": ["examen", "clinique"],
    "prixConsultation": ["prix", "coût", "cout", "tarif"],
    "urgence": ["urgence", "urgent"],
    "typeConsultation": ["type", "première", "premiere", "suivi", "contrôle", "controle"],
    "ordonnanceEmise": ["ordonnance", "prescription"],
    "effectuéePar": ["effectuée par", "effectuee par", "médecin", "medecin", "docteur"],
    "concernePatient": ["concerne", "patient"],
    "diagnostiqueMaladie": ["maladie", "diagnostique"],
    "identifieSymptome": ["symptôme", "symptome", "identifie"],
    "aboutitTraitement": ["traitement", "prescrit"]
}

# Mots-clés pour détecter une recherche de consultation
CONSULTATION_KEYWORDS = [
    "consultation", "consultations", "visite", "visites",
    "rendez-vous", "rdv", "séance", "seance",
    "première visite", "premiere visite", "suivi", "contrôle", "controle",
    "urgence", "examen clinique"
]


def detect_entity_type(question: str) -> str:
    """
    Détecte si la question concerne un médicament, symptôme, patient, organe, effet secondaire, médecin, consultation ou autre
    """
    q_lower = unidecode.unidecode(question.lower())
    
    # PRIORITÉ 1: Vérifier si "Dr" ou "Docteur" est présent → c'est un médecin
    if any(prefix in q_lower for prefix in ["dr ", "dr.", "docteur", "medecin", "praticien"]):
        return "medecin"
    
    # Compter les occurrences de mots-clés
    med_count = sum(1 for kw in MEDICAMENT_KEYWORDS if kw in q_lower)
    symp_count = sum(1 for kw in SYMPTOME_KEYWORDS if kw in q_lower)
    patient_count = sum(1 for kw in PATIENT_KEYWORDS if kw in q_lower)
    organe_count = sum(1 for kw in ORGANE_KEYWORDS if kw in q_lower)
    effet_count = sum(1 for kw in EFFET_SECONDAIRE_KEYWORDS if kw in q_lower)
    medecin_count = sum(1 for kw in MEDECIN_KEYWORDS if kw in q_lower)
    consultation_count = sum(1 for kw in CONSULTATION_KEYWORDS if kw in q_lower)
    
    # Déterminer le type avec le plus de mots-clés
    max_count = max(med_count, symp_count, patient_count, organe_count, effet_count, medecin_count, consultation_count)
    
    if max_count == 0:
        return "unknown"
    
    if med_count == max_count and med_count > 0:
        return "medicament"
    elif symp_count == max_count and symp_count > 0:
        return "symptome"
    elif patient_count == max_count and patient_count > 0:
        return "patient"
    elif organe_count == max_count and organe_count > 0:
        return "organe"
    elif effet_count == max_count and effet_count > 0:
        return "effet_secondaire"
    elif medecin_count == max_count and medecin_count > 0:
        return "medecin"
    elif consultation_count == max_count and consultation_count > 0:
        return "consultation"
    
    # Par défaut, essayer de détecter par le contexte
    if any(word in q_lower for word in ["traite", "soigne", "dose", "posologie"]):
        return "medicament"
    elif any(word in q_lower for word in ["ressent", "presente", "symptôme"]):
        return "symptome"
    elif any(word in q_lower for word in ["qui", "patient", "personne"]):
        return "patient"
    elif any(word in q_lower for word in ["organe", "systeme", "fonction"]):
        return "organe"
    elif any(word in q_lower for word in ["effet", "reaction", "indesirable"]):
        return "effet_secondaire"
    elif any(word in q_lower for word in ["docteur", "praticien", "specialiste"]):
        return "medecin"
    elif any(word in q_lower for word in ["visite", "rendez-vous", "seance"]):
        return "consultation"
    
    return "unknown"


def extract_entity_names(question: str, entity_type: str) -> list:
    """
    Extrait les noms d'entités (médicaments ou symptômes) de la question
    """
    doc = nlp(question)
    entities = []
    
    # Essayer d'extraire avec spaCy
    for ent in doc.ents:
        if ent.label_ in ["MISC", "PRODUCT"]:
            entities.append(ent.text.strip().capitalize())
    
    # Patterns spécifiques pour médicaments
    if entity_type == "medicament":
        # Chercher des noms propres de médicaments connus
        known_meds = [
            "Paracétamol", "Paracetamol", "Insuline", "InfusionThym", "Infusion Thym",
            "Aspirine", "Ibuprofène", "Ibuprofen", "Ventoline", 
            "Amoxicilline", "Doliprane", "Metformine", "Spasfon",
            "VoltareneGel", "Voltarene", "NicotinellPatch", "Nicotinell", "Biseptine"
        ]
        for med in known_meds:
            if med.lower() in question.lower():
                # Mapper vers le nom exact de l'ontologie
                med_map = {
                    "paracetamol": "Paracétamol",
                    "paracétamol": "Paracétamol",
                    "ibuprofen": "Ibuprofène",
                    "ibuprofène": "Ibuprofène",
                    "infusion thym": "InfusionThym",
                    "voltarene": "VoltareneGel",
                    "nicotinell": "NicotinellPatch"
                }
                mapped_name = med_map.get(med.lower(), med)
                entities.append(mapped_name)
    
    # Patterns spécifiques pour symptômes
    elif entity_type == "symptome":
        known_symptoms = [
            "Fièvre", "Toux", "MauxDeTête", "Maux de tête", "Fatigue", 
            "Essoufflement", "DouleurThoracique", "Douleur thoracique",
            "Nausées", "Nausée", "DouleurGorge", "Douleur de gorge", "Douleur gorge"
        ]
        for symp in known_symptoms:
            if symp.lower() in question.lower():
                # Mapper vers le nom exact de l'ontologie
                symptom_map = {
                    "maux de tête": "MauxDeTête",
                    "mauxdetête": "MauxDeTête",
                    "douleur thoracique": "DouleurThoracique",
                    "douleurthoracique": "DouleurThoracique",
                    "douleur de gorge": "DouleurGorge",
                    "douleur gorge": "DouleurGorge",
                    "douleurgorge": "DouleurGorge",
                    "nausée": "Nausées",
                    "fièvre": "Fièvre",
                    "toux": "Toux",
                    "fatigue": "Fatigue",
                    "essoufflement": "Essoufflement"
                }
                mapped_name = symptom_map.get(symp.lower(), symp)
                entities.append(mapped_name)
    
    # Patterns spécifiques pour patients
    elif entity_type == "patient":
        known_patients = ["Ali", "Fatma", "Ahmed", "Said", "Lina"]
        for patient in known_patients:
            # Vérifier que le nom du patient n'est pas partie d'un autre mot (comme Benali)
            # et qu'il n'est pas précédé de "Dr"
            if patient.lower() in question.lower():
                # Vérifier qu'il n'y a pas "Dr" avant
                import re
                pattern = r'\b' + re.escape(patient.lower()) + r'\b'
                if re.search(pattern, question.lower()) and "dr" not in question.lower():
                    entities.append(patient)
    
    # Patterns spécifiques pour organes
    elif entity_type == "organe":
        known_organes = ["Coeur", "Poumons", "Foie", "Cerveau", "Rein", "Estomac"]
        for organe in known_organes:
            if organe.lower() in question.lower():
                entities.append(organe)
    
    # Patterns spécifiques pour effets secondaires
    elif entity_type == "effet_secondaire":
        known_effets = ["Somnolence", "NauséesMédicament", "Hypoglycémie", "Allergie", "Vomissement"]
        for effet in known_effets:
            if effet.lower() in question.lower():
                entities.append(effet)
    
    # Patterns spécifiques pour médecins
    elif entity_type == "medecin":
        known_medecins = ["Dr_Benali", "Dr_Karim", "DrMartin", "Dr Benali", "Dr Karim", "Benali", "Karim", "Martin"]
        for medecin in known_medecins:
            if medecin.lower() in question.lower():
                # Mapper vers le nom exact de l'ontologie
                medecin_map = {
                    "dr benali": "Dr_Benali",
                    "dr_benali": "Dr_Benali",
                    "benali": "Dr_Benali",
                    "dr karim": "Dr_Karim",
                    "dr_karim": "Dr_Karim",
                    "karim": "Dr_Karim",
                    "drmartin": "DrMartin",
                    "dr martin": "DrMartin",
                    "martin": "DrMartin"
                }
                mapped_name = medecin_map.get(medecin.lower(), medecin)
                entities.append(mapped_name)
    
    # Patterns spécifiques pour consultations
    elif entity_type == "consultation":
        # Mapping des IDs et noms complets
        consultation_mapping = {
            "consultation001": "Consultation001",
            "cons-001": "Consultation001",
            "cons001": "Consultation001",
            "consultation002": "Consultation002",
            "cons-002": "Consultation002",
            "cons002": "Consultation002",
            "consultation003": "Consultation003",
            "cons-003": "Consultation003",
            "cons003": "Consultation003"
        }
        
        q_lower = question.lower()
        for key, value in consultation_mapping.items():
            if key in q_lower:
                entities.append(value)
    
    # Nettoyer les doublons
    entities = list(dict.fromkeys(entities))
    
    return entities if entities else ["Unknown"]


def detect_properties(question: str, entity_type: str) -> set:
    """
    Détecte les propriétés demandées dans la question
    """
    q_norm = unidecode.unidecode(question.lower())
    detected_props = set()
    
    if entity_type == "medicament":
        property_map = MEDICAMENT_PROPERTIES
    elif entity_type == "symptome":
        property_map = SYMPTOME_PROPERTIES
    elif entity_type == "patient":
        property_map = PATIENT_PROPERTIES
    elif entity_type == "organe":
        property_map = ORGANE_PROPERTIES
    elif entity_type == "effet_secondaire":
        property_map = EFFET_SECONDAIRE_PROPERTIES
    elif entity_type == "medecin":
        property_map = MEDECIN_PROPERTIES
    elif entity_type == "consultation":
        property_map = CONSULTATION_PROPERTIES
    else:
        return set()
    
    for prop, synonyms in property_map.items():
        for syn in synonyms:
            # Normaliser le synonyme aussi pour la comparaison
            syn_norm = unidecode.unidecode(syn.lower())
            if syn_norm in q_norm:
                detected_props.add(prop)
                break
    
    # Si aucune propriété détectée, retourner le nom par défaut
    if not detected_props:
        if entity_type == "medicament":
            detected_props.add("aNomT")
        elif entity_type == "symptome":
            detected_props.add("aNomS")
        elif entity_type == "patient":
            detected_props.add("aNom")
        elif entity_type == "organe":
            detected_props.add("nomOrgane")
        elif entity_type == "effet_secondaire":
            detected_props.add("nomEffet")
        elif entity_type == "medecin":
            detected_props.add("nomMedecin")
        elif entity_type == "consultation":
            detected_props.add("dateConsultation")
    
    return detected_props


def build_medicament_query(medicament_name: str, properties: set) -> str:
    """
    Construit une requête SPARQL pour un médicament
    """
    # Sanitize variable names
    var_map = {}
    for prop in properties:
        safe = unidecode.unidecode(prop)
        safe = re.sub(r"[^A-Za-z0-9_]", "", safe)
        if re.match(r"^[0-9]", safe):
            safe = "v_" + safe
        var_map[prop] = safe
    
    select_vars = " ".join(f"?{var_map[prop]}" for prop in properties)
    
    # Construire les patterns de triplets
    triple_patterns = []
    for prop in properties:
        if prop == "traite":
            # Relation vers Maladie
            triple_patterns.append(
                f"  untitled-ontology-5:{medicament_name} untitled-ontology-5:{prop} ?{var_map[prop]} ."
            )
            # Récupérer aussi le nom de la maladie
            triple_patterns.append(
                f"  ?{var_map[prop]} untitled-ontology-5:aNomT ?{var_map[prop]}_nom ."
            )
        elif prop == "aImpact":
            # Relation vers ImpactEnvironnemental
            triple_patterns.append(
                f"  untitled-ontology-5:{medicament_name} untitled-ontology-5:{prop} ?{var_map[prop]} ."
            )
        elif prop == "interagitAvec" or prop == "contreindiqueAvec":
            # Relation vers un autre Medicament - récupérer le nom
            triple_patterns.append(
                f"  untitled-ontology-5:{medicament_name} untitled-ontology-5:{prop} ?{var_map[prop]}_entity ."
            )
            triple_patterns.append(
                f"  ?{var_map[prop]}_entity untitled-ontology-5:aNomT ?{var_map[prop]} ."
            )
        elif prop == "provoqueEffetSecondaire":
            # Relation vers EffetSecondaire
            triple_patterns.append(
                f"  untitled-ontology-5:{medicament_name} untitled-ontology-5:{prop} ?{var_map[prop]}_entity ."
            )
            triple_patterns.append(
                f"  ?{var_map[prop]}_entity untitled-ontology-5:nomEffet ?{var_map[prop]} ."
            )
        else:
            # Data property
            triple_patterns.append(
                f"  untitled-ontology-5:{medicament_name} untitled-ontology-5:{prop} ?{var_map[prop]} ."
            )
    
    triple_patterns_str = "\n".join(triple_patterns)
    
    query = f"""{PREFIX}
SELECT {select_vars} WHERE {{
  untitled-ontology-5:{medicament_name} a ?cls .
  ?cls rdfs:subClassOf* untitled-ontology-5:Médicament .
{triple_patterns_str}
}}"""
    
    return query


def build_symptome_query(symptome_name: str, properties: set) -> str:
    """
    Construit une requête SPARQL pour un symptôme
    """
    # Sanitize variable names
    var_map = {}
    for prop in properties:
        safe = unidecode.unidecode(prop)
        safe = re.sub(r"[^A-Za-z0-9_]", "", safe)
        if re.match(r"^[0-9]", safe):
            safe = "v_" + safe
        var_map[prop] = safe
    
    select_vars = " ".join(f"?{var_map[prop]}" for prop in properties)
    
    # Construire les patterns de triplets
    triple_patterns = []
    for prop in properties:
        if prop == "présente":
            # Relation inverse: Patient présente Symptôme - récupérer le nom du patient
            triple_patterns.append(
                f"  ?{var_map[prop]}_entity untitled-ontology-5:présente untitled-ontology-5:{symptome_name} ."
            )
            triple_patterns.append(
                f"  ?{var_map[prop]}_entity untitled-ontology-5:aNom ?{var_map[prop]} ."
            )
        elif prop == "aSymptôme":
            # Relation inverse: Maladie a Symptôme - récupérer le nom de la maladie
            triple_patterns.append(
                f"  ?{var_map[prop]}_entity untitled-ontology-5:aSymptôme untitled-ontology-5:{symptome_name} ."
            )
            triple_patterns.append(
                f"  ?{var_map[prop]}_entity untitled-ontology-5:aNomT ?{var_map[prop]} ."
            )
        elif prop == "indiquePresenceDe":
            # Relation vers Maladie - récupérer le nom
            triple_patterns.append(
                f"  untitled-ontology-5:{symptome_name} untitled-ontology-5:{prop} ?{var_map[prop]}_entity ."
            )
            triple_patterns.append(
                f"  ?{var_map[prop]}_entity untitled-ontology-5:aNomT ?{var_map[prop]} ."
            )
        elif prop == "observéPar" or prop == "évaluéPar":
            # Relation vers Medecin - récupérer le nom
            triple_patterns.append(
                f"  untitled-ontology-5:{symptome_name} untitled-ontology-5:{prop} ?{var_map[prop]}_entity ."
            )
            triple_patterns.append(
                f"  ?{var_map[prop]}_entity untitled-ontology-5:nomMedecin ?{var_map[prop]} ."
            )
        elif prop == "nécessiteExamen":
            # Relation vers un type d'examen (propriété texte généralement)
            triple_patterns.append(
                f"  untitled-ontology-5:{symptome_name} untitled-ontology-5:{prop} ?{var_map[prop]} ."
            )
        else:
            # Data property
            triple_patterns.append(
                f"  untitled-ontology-5:{symptome_name} untitled-ontology-5:{prop} ?{var_map[prop]} ."
            )
    
    triple_patterns_str = "\n".join(triple_patterns)
    
    query = f"""{PREFIX}
SELECT {select_vars} WHERE {{
{triple_patterns_str}
}}"""
    
    return query


def build_patient_query(patient_name: str, properties: set) -> str:
    """
    Construit une requête SPARQL pour un patient avec OPTIONAL sur toutes les propriétés
    """
    # Sanitize variable names
    var_map = {}
    for prop in properties:
        safe = unidecode.unidecode(prop)
        safe = re.sub(r"[^A-Za-z0-9_]", "", safe)
        if re.match(r"^[0-9]", safe):
            safe = "v_" + safe
        var_map[prop] = safe
    
    select_vars = " ".join(f"?{var_map[prop]}" for prop in properties)
    
    # Construire les patterns de triplets avec OPTIONAL
    triple_patterns = []
    for prop in properties:
        if prop == "présente":
            # Relation vers Symptôme - récupérer le nom du symptôme
            triple_patterns.append(
                f"  OPTIONAL {{\n"
                f"    untitled-ontology-5:{patient_name} untitled-ontology-5:{prop} ?{var_map[prop]}_entity .\n"
                f"    ?{var_map[prop]}_entity untitled-ontology-5:aNomS ?{var_map[prop]} .\n"
                f"  }}"
            )
        elif prop == "souffreDe":
            # Relation vers Maladie - récupérer le nom de la maladie
            triple_patterns.append(
                f"  OPTIONAL {{\n"
                f"    untitled-ontology-5:{patient_name} untitled-ontology-5:{prop} ?{var_map[prop]}_entity .\n"
                f"    ?{var_map[prop]}_entity untitled-ontology-5:aNomT ?{var_map[prop]} .\n"
                f"  }}"
            )
        else:
            # Data property
            triple_patterns.append(
                f"  OPTIONAL {{ untitled-ontology-5:{patient_name} untitled-ontology-5:{prop} ?{var_map[prop]} . }}"
            )
    
    triple_patterns_str = "\n".join(triple_patterns)
    
    query = f"""{PREFIX}
SELECT {select_vars} WHERE {{
  untitled-ontology-5:{patient_name} a untitled-ontology-5:Patient .
{triple_patterns_str}
}}"""
    
    return query


def build_organe_query(organe_name: str, properties: set) -> str:
    """
    Construit une requête SPARQL pour un organe avec OPTIONAL pour chaque propriété
    """
    # Sanitize variable names
    var_map = {}
    for prop in properties:
        safe = unidecode.unidecode(prop)
        safe = re.sub(r"[^A-Za-z0-9_]", "", safe)
        if re.match(r"^[0-9]", safe):
            safe = "v_" + safe
        var_map[prop] = safe
    
    select_vars = " ".join(f"?{var_map[prop]}" for prop in properties)
    
    # Construire les patterns OPTIONAL
    optional_patterns = []
    for prop in properties:
        if prop == "affectéPar":
            # Object property - Résoudre le nom de la maladie
            optional_patterns.append(
                f"  OPTIONAL {{\n"
                f"    untitled-ontology-5:{organe_name} untitled-ontology-5:{prop} ?maladie_{var_map[prop]} .\n"
                f"    OPTIONAL {{ ?maladie_{var_map[prop]} untitled-ontology-5:nomMaladie ?nom_maladie_{var_map[prop]} . }}\n"
                f"    BIND(COALESCE(?nom_maladie_{var_map[prop]}, STR(?maladie_{var_map[prop]})) AS ?{var_map[prop]})\n"
                f"  }}"
            )
        else:
            # Data property - OPTIONAL simple
            optional_patterns.append(
                f"  OPTIONAL {{ untitled-ontology-5:{organe_name} untitled-ontology-5:{prop} ?{var_map[prop]} . }}"
            )
    
    optional_patterns_str = "\n".join(optional_patterns)
    
    query = f"""{PREFIX}
SELECT {select_vars} WHERE {{
  untitled-ontology-5:{organe_name} a untitled-ontology-5:Organe .
{optional_patterns_str}
}}"""
    
    return query


def build_effet_secondaire_query(effet_name: str, properties: set) -> str:
    """
    Construit une requête SPARQL pour un effet secondaire avec OPTIONAL pour chaque propriété
    """
    # Sanitize variable names
    var_map = {}
    for prop in properties:
        safe = unidecode.unidecode(prop)
        safe = re.sub(r"[^A-Za-z0-9_]", "", safe)
        if re.match(r"^[0-9]", safe):
            safe = "v_" + safe
        var_map[prop] = safe
    
    select_vars = " ".join(f"?{var_map[prop]}" for prop in properties)
    
    # Construire les patterns OPTIONAL
    optional_patterns = []
    for prop in properties:
        if prop == "causéPar":
            # Object property - Résoudre le nom du médicament
            optional_patterns.append(
                f"  OPTIONAL {{\n"
                f"    untitled-ontology-5:{effet_name} untitled-ontology-5:{prop} ?medicament_{var_map[prop]} .\n"
                f"    OPTIONAL {{ ?medicament_{var_map[prop]} untitled-ontology-5:aNomT ?nom_medicament_{var_map[prop]} . }}\n"
                f"    BIND(COALESCE(?nom_medicament_{var_map[prop]}, STR(?medicament_{var_map[prop]})) AS ?{var_map[prop]})\n"
                f"  }}"
            )
        elif prop == "affectePatient":
            # Object property - Résoudre le nom du patient
            optional_patterns.append(
                f"  OPTIONAL {{\n"
                f"    untitled-ontology-5:{effet_name} untitled-ontology-5:{prop} ?patient_{var_map[prop]} .\n"
                f"    OPTIONAL {{ ?patient_{var_map[prop]} untitled-ontology-5:aNom ?nom_patient_{var_map[prop]} . }}\n"
                f"    BIND(COALESCE(?nom_patient_{var_map[prop]}, STR(?patient_{var_map[prop]})) AS ?{var_map[prop]})\n"
                f"  }}"
            )
        elif prop == "peutConduireA":
            # Object property - Résoudre le nom de la maladie
            optional_patterns.append(
                f"  OPTIONAL {{\n"
                f"    untitled-ontology-5:{effet_name} untitled-ontology-5:{prop} ?maladie_{var_map[prop]} .\n"
                f"    OPTIONAL {{ ?maladie_{var_map[prop]} untitled-ontology-5:nomMaladie ?nom_maladie_{var_map[prop]} . }}\n"
                f"    BIND(COALESCE(?nom_maladie_{var_map[prop]}, STR(?maladie_{var_map[prop]})) AS ?{var_map[prop]})\n"
                f"  }}"
            )
        else:
            # Data property - OPTIONAL simple
            optional_patterns.append(
                f"  OPTIONAL {{ untitled-ontology-5:{effet_name} untitled-ontology-5:{prop} ?{var_map[prop]} . }}"
            )
    
    optional_patterns_str = "\n".join(optional_patterns)
    
    query = f"""{PREFIX}
SELECT {select_vars} WHERE {{
  untitled-ontology-5:{effet_name} a untitled-ontology-5:EffetSecondaire .
{optional_patterns_str}
}}"""
    
    return query


def build_medecin_query(medecin_name: str, properties: set) -> str:
    """
    Construit une requête SPARQL pour un médecin avec OPTIONAL sur toutes les propriétés
    """
    # Sanitize variable names
    var_map = {}
    for prop in properties:
        safe = unidecode.unidecode(prop)
        safe = re.sub(r"[^A-Za-z0-9_]", "", safe)
        if re.match(r"^[0-9]", safe):
            safe = "v_" + safe
        var_map[prop] = safe
    
    select_vars = " ".join(f"?{var_map[prop]}" for prop in properties)
    
    # Construire les patterns de triplets avec OPTIONAL
    triple_patterns = []
    for prop in properties:
        if prop == "soigne":
            # Relation vers Patient - récupérer le nom
            triple_patterns.append(
                f"  OPTIONAL {{\n"
                f"    untitled-ontology-5:{medecin_name} untitled-ontology-5:{prop} ?{var_map[prop]}_entity .\n"
                f"    ?{var_map[prop]}_entity untitled-ontology-5:aNom ?{var_map[prop]} .\n"
                f"  }}"
            )
        elif prop == "diagnostique":
            # Relation vers Maladie - récupérer le nom
            triple_patterns.append(
                f"  OPTIONAL {{\n"
                f"    untitled-ontology-5:{medecin_name} untitled-ontology-5:{prop} ?{var_map[prop]}_entity .\n"
                f"    ?{var_map[prop]}_entity untitled-ontology-5:aNomT ?{var_map[prop]} .\n"
                f"  }}"
            )
        elif prop == "prescrit":
            # Relation vers Médicament - récupérer le nom
            triple_patterns.append(
                f"  OPTIONAL {{\n"
                f"    untitled-ontology-5:{medecin_name} untitled-ontology-5:{prop} ?{var_map[prop]}_entity .\n"
                f"    ?{var_map[prop]}_entity untitled-ontology-5:aNomT ?{var_map[prop]} .\n"
                f"  }}"
            )
        elif prop == "ordonneExamen":
            # Relation vers Examen (peut être juste l'URI)
            triple_patterns.append(
                f"  OPTIONAL {{ untitled-ontology-5:{medecin_name} untitled-ontology-5:{prop} ?{var_map[prop]} . }}"
            )
        else:
            # Data property
            triple_patterns.append(
                f"  OPTIONAL {{ untitled-ontology-5:{medecin_name} untitled-ontology-5:{prop} ?{var_map[prop]} . }}"
            )
    
    triple_patterns_str = "\n".join(triple_patterns)
    
    query = f"""{PREFIX}
SELECT {select_vars} WHERE {{
  untitled-ontology-5:{medecin_name} a untitled-ontology-5:Médecin .
{triple_patterns_str}
}}"""
    
    return query


def build_consultation_query(consultation_name: str, properties: set) -> str:
    """
    Construit une requête SPARQL pour une consultation avec OPTIONAL pour chaque propriété
    """
    # Sanitize variable names
    var_map = {}
    for prop in properties:
        safe = unidecode.unidecode(prop)
        safe = re.sub(r"[^A-Za-z0-9_]", "", safe)
        if re.match(r"^[0-9]", safe):
            safe = "v_" + safe
        var_map[prop] = safe
    
    select_vars = " ".join(f"?{var_map[prop]}" for prop in properties)
    
    # Construire les patterns de triplets avec OPTIONAL pour chaque propriété
    optional_patterns = []
    for prop in properties:
        if prop in ["effectuéePar", "concernePatient", "diagnostiqueMaladie", "identifieSymptome", "aboutitTraitement", "préconiseExamen"]:
            # Object properties - Résoudre le nom lisible
            if prop == "effectuéePar":
                optional_patterns.append(
                    f"  OPTIONAL {{\n"
                    f"    untitled-ontology-5:{consultation_name} untitled-ontology-5:{prop} ?medecin_{var_map[prop]} .\n"
                    f"    OPTIONAL {{ ?medecin_{var_map[prop]} untitled-ontology-5:nomMedecin ?nom_medecin_{var_map[prop]} . }}\n"
                    f"    OPTIONAL {{ ?medecin_{var_map[prop]} untitled-ontology-5:prenomMedecin ?prenom_medecin_{var_map[prop]} . }}\n"
                    f"    BIND(COALESCE(CONCAT(?prenom_medecin_{var_map[prop]}, \" \", ?nom_medecin_{var_map[prop]}), STR(?medecin_{var_map[prop]})) AS ?{var_map[prop]})\n"
                    f"  }}"
                )
            elif prop == "concernePatient":
                optional_patterns.append(
                    f"  OPTIONAL {{\n"
                    f"    untitled-ontology-5:{consultation_name} untitled-ontology-5:{prop} ?patient_{var_map[prop]} .\n"
                    f"    OPTIONAL {{ ?patient_{var_map[prop]} untitled-ontology-5:aNom ?nom_patient_{var_map[prop]} . }}\n"
                    f"    BIND(COALESCE(?nom_patient_{var_map[prop]}, STR(?patient_{var_map[prop]})) AS ?{var_map[prop]})\n"
                    f"  }}"
                )
            elif prop == "diagnostiqueMaladie":
                optional_patterns.append(
                    f"  OPTIONAL {{\n"
                    f"    untitled-ontology-5:{consultation_name} untitled-ontology-5:{prop} ?maladie_{var_map[prop]} .\n"
                    f"    OPTIONAL {{ ?maladie_{var_map[prop]} untitled-ontology-5:nomMaladie ?nom_maladie_{var_map[prop]} . }}\n"
                    f"    BIND(COALESCE(?nom_maladie_{var_map[prop]}, STR(?maladie_{var_map[prop]})) AS ?{var_map[prop]})\n"
                    f"  }}"
                )
            elif prop == "identifieSymptome":
                optional_patterns.append(
                    f"  OPTIONAL {{\n"
                    f"    untitled-ontology-5:{consultation_name} untitled-ontology-5:{prop} ?symptome_{var_map[prop]} .\n"
                    f"    OPTIONAL {{ ?symptome_{var_map[prop]} untitled-ontology-5:aNomS ?nom_symptome_{var_map[prop]} . }}\n"
                    f"    BIND(COALESCE(?nom_symptome_{var_map[prop]}, STR(?symptome_{var_map[prop]})) AS ?{var_map[prop]})\n"
                    f"  }}"
                )
            elif prop == "aboutitTraitement":
                optional_patterns.append(
                    f"  OPTIONAL {{\n"
                    f"    untitled-ontology-5:{consultation_name} untitled-ontology-5:{prop} ?traitement_{var_map[prop]} .\n"
                    f"    OPTIONAL {{ ?traitement_{var_map[prop]} untitled-ontology-5:aNomT ?nom_traitement_{var_map[prop]} . }}\n"
                    f"    BIND(COALESCE(?nom_traitement_{var_map[prop]}, STR(?traitement_{var_map[prop]})) AS ?{var_map[prop]})\n"
                    f"  }}"
                )
            elif prop == "préconiseExamen":
                optional_patterns.append(
                    f"  OPTIONAL {{\n"
                    f"    untitled-ontology-5:{consultation_name} untitled-ontology-5:{prop} ?examen_{var_map[prop]} .\n"
                    f"    OPTIONAL {{ ?examen_{var_map[prop]} untitled-ontology-5:nomExamen ?nom_examen_{var_map[prop]} . }}\n"
                    f"    BIND(COALESCE(?nom_examen_{var_map[prop]}, STR(?examen_{var_map[prop]})) AS ?{var_map[prop]})\n"
                    f"  }}"
                )
            else:
                # Générique pour autres object properties
                optional_patterns.append(
                    f"  OPTIONAL {{ untitled-ontology-5:{consultation_name} untitled-ontology-5:{prop} ?{var_map[prop]} . }}"
                )
        else:
            # Data property - OPTIONAL simple
            optional_patterns.append(
                f"  OPTIONAL {{ untitled-ontology-5:{consultation_name} untitled-ontology-5:{prop} ?{var_map[prop]} . }}"
            )
    
    optional_patterns_str = "\n".join(optional_patterns)
    
    query = f"""{PREFIX}
SELECT {select_vars} WHERE {{
  untitled-ontology-5:{consultation_name} a untitled-ontology-5:Consultation .
{optional_patterns_str}
}}"""
    
    return query


def build_list_query(entity_type: str) -> str:
    """
    Construit une requête pour lister tous les médicaments, symptômes, patients, organes, effets secondaires, médecins ou consultations
    """
    if entity_type == "medicament":
        query = f"""{PREFIX}
SELECT ?medicament ?nom ?dosage ?duree ?maladie WHERE {{
  ?medicament a ?cls .
  ?cls rdfs:subClassOf* untitled-ontology-5:Médicament .
  ?medicament untitled-ontology-5:aNomT ?nom .
  OPTIONAL {{ ?medicament untitled-ontology-5:dosage ?dosage . }}
  OPTIONAL {{ ?medicament untitled-ontology-5:duréeTraitement ?duree . }}
  OPTIONAL {{ ?medicament untitled-ontology-5:traite ?maladie . }}
}}"""
    elif entity_type == "symptome":
        query = f"""{PREFIX}
SELECT ?symptome ?nom ?patient ?maladie WHERE {{
  ?symptome a untitled-ontology-5:Symptôme .
  ?symptome untitled-ontology-5:aNomS ?nom .
  OPTIONAL {{ ?patient untitled-ontology-5:présente ?symptome . }}
  OPTIONAL {{ ?maladie untitled-ontology-5:aSymptôme ?symptome . }}
}}"""
    elif entity_type == "patient":
        query = f"""{PREFIX}
SELECT ?patient ?nom ?age ?sexe ?symptome ?maladie WHERE {{
  ?patient a untitled-ontology-5:Patient .
  ?patient untitled-ontology-5:aNom ?nom .
  OPTIONAL {{ ?patient untitled-ontology-5:âgePatient ?age . }}
  OPTIONAL {{ ?patient untitled-ontology-5:aSexe ?sexe . }}
  OPTIONAL {{ ?patient untitled-ontology-5:présente ?symptome . }}
  OPTIONAL {{ ?patient untitled-ontology-5:souffreDe ?maladie . }}
}}"""
    elif entity_type == "organe":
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
    elif entity_type == "effet_secondaire":
        query = f"""{PREFIX}
SELECT ?effet ?nom ?description ?gravite ?frequence ?medicament ?patient WHERE {{
  ?effet a untitled-ontology-5:EffetSecondaire .
  ?effet untitled-ontology-5:nomEffet ?nom .
  OPTIONAL {{ ?effet untitled-ontology-5:description ?description . }}
  OPTIONAL {{ ?effet untitled-ontology-5:gravitéEffet ?gravite . }}
  OPTIONAL {{ ?effet untitled-ontology-5:fréquence ?frequence . }}
  OPTIONAL {{ ?effet untitled-ontology-5:causéPar ?medicament . }}
  OPTIONAL {{ ?effet untitled-ontology-5:affectePatient ?patient . }}
}}"""
    elif entity_type == "medecin":
        query = f"""{PREFIX}
SELECT ?medecin ?nom ?prenom ?specialite ?experience ?tarif ?conventionne ?patient WHERE {{
  ?medecin a untitled-ontology-5:Médecin .
  OPTIONAL {{ ?medecin untitled-ontology-5:nomMedecin ?nom . }}
  OPTIONAL {{ ?medecin untitled-ontology-5:prenomMedecin ?prenom . }}
  OPTIONAL {{ ?medecin untitled-ontology-5:spécialité ?specialite . }}
  OPTIONAL {{ ?medecin untitled-ontology-5:annéesExpérience ?experience . }}
  OPTIONAL {{ ?medecin untitled-ontology-5:tarifConsultation ?tarif . }}
  OPTIONAL {{ ?medecin untitled-ontology-5:conventionné ?conventionne . }}
  OPTIONAL {{ ?medecin untitled-ontology-5:soigne ?patient . }}
}}"""
    elif entity_type == "consultation":
        query = f"""{PREFIX}
SELECT ?consultation ?date ?medecin ?patient ?maladie ?type ?prix WHERE {{
  ?consultation a untitled-ontology-5:Consultation .
  OPTIONAL {{ ?consultation untitled-ontology-5:dateConsultation ?date . }}
  OPTIONAL {{ ?consultation untitled-ontology-5:effectuéePar ?medecin . }}
  OPTIONAL {{ ?consultation untitled-ontology-5:concernePatient ?patient . }}
  OPTIONAL {{ ?consultation untitled-ontology-5:diagnostiqueMaladie ?maladie . }}
  OPTIONAL {{ ?consultation untitled-ontology-5:typeConsultation ?type . }}
  OPTIONAL {{ ?consultation untitled-ontology-5:prixConsultation ?prix . }}
}}"""
    else:
        return None
    
    return query


def build_reverse_query(question: str, entity_type: str) -> str:
    """
    Construit une requête inversée comme "Quels médicaments traitent la Grippe?"
    """
    q_lower = unidecode.unidecode(question.lower())
    
    # Extraire la maladie/symptôme/organe mentionné
    known_maladies = ["grippe", "asthme", "diabete", "hypertension", "migraine", "infection"]
    known_symptomes = [
        "fievre", "toux", "douleur", "fatigue", "nausee", "nausees",
        "maux de tete", "mauxdetete", "essoufflement", 
        "douleur thoracique", "douleurthoracique",
        "douleur gorge", "douleurgorge", "douleur de gorge"
    ]
    known_organes = ["coeur", "poumons", "foie", "cerveau", "rein", "estomac"]
    known_patients = ["ali", "fatma", "ahmed", "said", "lina"]
    
    target_entity = None
    target_type = None
    
    # Chercher une maladie
    for maladie in known_maladies:
        if maladie in q_lower:
            target_entity = maladie.capitalize()
            target_type = "maladie"
            break
    
    # Chercher un symptôme si pas de maladie trouvée
    if not target_entity:
        for symptome in known_symptomes:
            if symptome in q_lower:
                # Mapper vers le nom exact dans l'ontologie
                symptome_map = {
                    "fievre": "Fièvre",
                    "toux": "Toux",
                    "maux de tete": "MauxDeTête",
                    "mauxdetete": "MauxDeTête",
                    "fatigue": "Fatigue",
                    "essoufflement": "Essoufflement",
                    "douleur thoracique": "DouleurThoracique",
                    "douleurthoracique": "DouleurThoracique",
                    "nausee": "Nausées",
                    "nausees": "Nausées",
                    "douleur gorge": "DouleurGorge",
                    "douleurgorge": "DouleurGorge",
                    "douleur de gorge": "DouleurGorge",
                    "douleur": "DouleurThoracique"  # Par défaut
                }
                target_entity = symptome_map.get(symptome, symptome.capitalize())
                target_type = "symptome"
                break
    
    # Chercher un organe
    if not target_entity:
        for organe in known_organes:
            if organe in q_lower:
                target_entity = organe.capitalize()
                target_type = "organe"
                break
    
    # Chercher un patient
    if not target_entity:
        for patient in known_patients:
            if patient in q_lower:
                target_entity = patient.capitalize()
                target_type = "patient"
                break
    
    if not target_entity:
        return None
    
    # Construire la requête selon le type de question
    if entity_type == "medicament":
        if target_type == "maladie":
            # "Quels médicaments traitent la Grippe?"
            query = f"""{PREFIX}
SELECT ?medicament ?nom WHERE {{
  ?medicament a ?cls .
  ?cls rdfs:subClassOf* untitled-ontology-5:Médicament .
  ?medicament untitled-ontology-5:traite untitled-ontology-5:{target_entity} .
  ?medicament untitled-ontology-5:aNomT ?nom .
}}"""
        elif target_type == "symptome":
            # "Quels médicaments soulagent la Toux?"
            query = f"""{PREFIX}
SELECT ?medicament ?nom WHERE {{
  ?medicament a ?cls .
  ?cls rdfs:subClassOf* untitled-ontology-5:Médicament .
  ?medicament untitled-ontology-5:traite ?maladie .
  ?maladie untitled-ontology-5:aSymptôme untitled-ontology-5:{target_entity} .
  ?medicament untitled-ontology-5:aNomT ?nom .
}}"""
        elif target_type == "organe":
            # "Quels médicaments affectent le Coeur?"
            query = f"""{PREFIX}
SELECT ?medicament ?nom WHERE {{
  ?medicament a ?cls .
  ?cls rdfs:subClassOf* untitled-ontology-5:Médicament .
  ?medicament untitled-ontology-5:provoqueEffetSecondaire ?effet .
  ?effet untitled-ontology-5:affecteOrgane untitled-ontology-5:{target_entity} .
  ?medicament untitled-ontology-5:aNomT ?nom .
}}"""
        else:
            return None
            
    elif entity_type == "symptome":
        if target_type == "maladie":
            # "Quels symptômes a l'Asthme?"
            query = f"""{PREFIX}
SELECT ?symptome ?nom WHERE {{
  untitled-ontology-5:{target_entity} untitled-ontology-5:aSymptôme ?symptome .
  ?symptome untitled-ontology-5:aNomS ?nom .
}}"""
        elif target_type == "symptome":
            # "Quels patients ont la Fièvre?" ou "Qui présente la Toux?"
            if any(word in q_lower for word in ["patient", "qui", "personne"]):
                query = f"""{PREFIX}
SELECT ?patient ?nom WHERE {{
  ?patient a untitled-ontology-5:Patient .
  ?patient untitled-ontology-5:présente untitled-ontology-5:{target_entity} .
  ?patient untitled-ontology-5:aNom ?nom .
}}"""
            else:
                return None
        else:
            return None
    elif entity_type == "patient":
        # "Quels patients souffrent de la Grippe?" ou "Qui a l'Asthme?"
        if target_type == "maladie":
            query = f"""{PREFIX}
SELECT ?patient ?nom WHERE {{
  ?patient a untitled-ontology-5:Patient .
  ?patient untitled-ontology-5:souffreDe untitled-ontology-5:{target_entity} .
  ?patient untitled-ontology-5:aNom ?nom .
}}"""
        elif target_type == "symptome":
            # "Quels patients ont la Fièvre?"
            query = f"""{PREFIX}
SELECT ?patient ?nom WHERE {{
  ?patient a untitled-ontology-5:Patient .
  ?patient untitled-ontology-5:présente untitled-ontology-5:{target_entity} .
  ?patient untitled-ontology-5:aNom ?nom .
}}"""
        else:
            return None
    else:
        return None
    
    return query


def question_to_sparql_medical(question: str) -> dict:
    """
    Point d'entrée principal: convertit une question en requête(s) SPARQL
    pour médicaments et symptômes
    
    Returns:
        dict avec:
        - entity_type: "medicament" | "symptome" | "unknown"
        - queries: liste de requêtes SPARQL
        - entities: liste des entités détectées
    """
    if not question.strip():
        return {"entity_type": "unknown", "queries": [], "entities": []}
    
    # Détecter le type d'entité
    entity_type = detect_entity_type(question)
    
    if entity_type == "unknown":
        return {"entity_type": "unknown", "queries": [], "entities": []}
    
    # Vérifier si c'est une demande de liste
    q_lower = question.lower()
    if any(word in q_lower for word in ["liste", "tous les", "toutes les", "quels sont"]):
        query = build_list_query(entity_type)
        return {
            "entity_type": entity_type,
            "queries": [{"query": query, "type": "list"}],
            "entities": []
        }
    
    # Vérifier si c'est une question inversée ("Quels médicaments traitent X?")
    q_norm = unidecode.unidecode(q_lower)
    reverse_patterns = [
        "quel", "quels", "quelle", "quelles",
        "traite", "traitent", "soigne", "soignent",
        "soulage", "soulagent", "guerit", "guerissent",
        "affecte", "affectent", "touche", "touchent"
    ]
    
    if any(pattern in q_norm for pattern in reverse_patterns):
        reverse_query = build_reverse_query(question, entity_type)
        if reverse_query:
            return {
                "entity_type": entity_type,
                "queries": [{"query": reverse_query, "type": "reverse"}],
                "entities": []
            }
    
    # Extraire les entités nommées
    entities = extract_entity_names(question, entity_type)
    
    # Détecter les propriétés demandées
    properties = detect_properties(question, entity_type)
    
    # Construire les requêtes
    queries = []
    for entity in entities:
        if entity_type == "medicament":
            query = build_medicament_query(entity, properties)
        elif entity_type == "symptome":
            query = build_symptome_query(entity, properties)
        elif entity_type == "patient":
            query = build_patient_query(entity, properties)
        elif entity_type == "organe":
            query = build_organe_query(entity, properties)
        elif entity_type == "effet_secondaire":
            query = build_effet_secondaire_query(entity, properties)
        elif entity_type == "medecin":
            query = build_medecin_query(entity, properties)
        elif entity_type == "consultation":
            query = build_consultation_query(entity, properties)
        else:
            continue
        
        queries.append({
            "entity": entity,
            "query": query,
            "type": "specific"
        })
    
    return {
        "entity_type": entity_type,
        "queries": queries,
        "entities": entities
    }


# ============= TESTS =============
if __name__ == "__main__":
    # Tests
    test_questions = [
        "Quel est le dosage du Paracétamol?",
        "Quels sont tous les médicaments disponibles?",
        "Qui présente le symptôme Fièvre?",
        "Liste tous les symptômes",
        "Quelle maladie traite l'Insuline?",
        "Quels sont les symptômes d'Ali?",
        "Quel âge a Fatma?",
        "Liste tous les patients",
        "Qui souffre d'Asthme?",
        "Quels médicaments peut prendre Ali?"
    ]
    
    for q in test_questions:
        print(f"\n{'='*60}")
        print(f"Question: {q}")
        result = question_to_sparql_medical(q)
        print(f"Type: {result['entity_type']}")
        print(f"Entités: {result['entities']}")
        for i, query_obj in enumerate(result['queries'], 1):
            print(f"\nRequête {i}:")
            print(query_obj['query'])
