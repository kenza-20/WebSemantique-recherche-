# 🏥 Documentation - Organes et Effets Secondaires

## 📋 Table des Matières

1. [Vue d'ensemble](#vue-densemble)
2. [Entité Organe](#entité-organe)
3. [Entité Effet Secondaire](#entité-effet-secondaire)
4. [API Endpoints](#api-endpoints)
5. [Questions Supportées](#questions-supportées)
6. [Exemples de Requêtes SPARQL](#exemples-de-requêtes-sparql)
7. [Tests](#tests)

---

## 🎯 Vue d'ensemble

Deux nouvelles entités ont été ajoutées au système de recherche sémantique médical:

- **Organe**: Parties anatomiques du corps humain affectées par les maladies
- **Effet Secondaire**: Réactions indésirables associées aux médicaments et traitements

---

## 🫀 Entité Organe

### Définition
Parties anatomiques du corps humain affectées par les maladies.

### Attributs (Data Properties)

| Attribut | Type | Description | Exemple |
|----------|------|-------------|---------|
| `idOrgane` | string | Identifiant unique | "ORG001" |
| `nomOrgane` | string | Nom de l'organe | "Cœur" |
| `système` | enum | Système organique | "Cardiovasculaire" |
| `fonction` | string | Fonction principale | "Pomper le sang" |
| `localisation` | string | Position anatomique | "Thorax" |
| `tailleApproximative` | string | Dimensions | "12 cm de longueur" |
| `poidsOrgane` | float | Poids en grammes | 300.0 |
| `vascularisation` | string | Vaisseaux sanguins | "Artères coronaires" |
| `innervation` | string | Nerfs associés | "Nerf vague" |

### Systèmes Organiques (Enum)
- **Cardiovasculaire**: Cœur, vaisseaux sanguins
- **Respiratoire**: Poumons, bronches
- **Digestif**: Foie, estomac, intestins
- **Nerveux**: Cerveau, moelle épinière
- **Musculosquelettique**: Muscles, os
- **Endocrinien**: Glandes hormonales
- **Urinaire**: Reins, vessie
- **Reproducteur**: Organes reproductifs

### Relations (Object Properties)

| Relation | Domaine | Range | Description |
|----------|---------|-------|-------------|
| `affectéPar` | Organe | Maladie | Maladies affectant l'organe |
| `appartientAuSysteme` | Organe | Système | Système organique |
| `examinéPar` | Organe | ExamenMedical | Examens médicaux |
| `traitéPar` | Organe | Traitement | Traitements appliqués |

### Instances Créées

#### 1. Cœur (ORG001)
```turtle
untitled-ontology-5:Coeur rdf:type owl:NamedIndividual ,
                                untitled-ontology-5:Organe ;
                       untitled-ontology-5:affectéPar untitled-ontology-5:Hypertension ;
                       untitled-ontology-5:idOrgane "ORG001" ;
                       untitled-ontology-5:nomOrgane "Cœur" ;
                       untitled-ontology-5:système "Cardiovasculaire" ;
                       untitled-ontology-5:fonction "Pomper le sang dans tout le corps" ;
                       untitled-ontology-5:localisation "Thorax, légèrement à gauche du sternum" ;
                       untitled-ontology-5:tailleApproximative "12 cm de longueur" ;
                       untitled-ontology-5:poidsOrgane 300.0 ;
                       untitled-ontology-5:vascularisation "Artères coronaires, veines cardiaques" ;
                       untitled-ontology-5:innervation "Nerf vague, nerf phrénique" .
```

#### 2. Poumons (ORG002)
- **Système**: Respiratoire
- **Fonction**: Échanges gazeux, oxygénation du sang
- **Poids**: 1250.0 g
- **Maladies**: Asthme, COVID-19

#### 3. Foie (ORG003)
- **Système**: Digestif
- **Fonction**: Détoxification, production de bile, métabolisme
- **Poids**: 1500.0 g

#### 4. Cerveau (ORG004)
- **Système**: Nerveux
- **Fonction**: Contrôle des fonctions corporelles, pensée, mémoire
- **Poids**: 1400.0 g

---

## 💊 Entité Effet Secondaire

### Définition
Réactions indésirables associées aux médicaments et traitements.

### Attributs (Data Properties)

| Attribut | Type | Description | Exemple |
|----------|------|-------------|---------|
| `idEffetSecondaire` | string | Identifiant unique | "ES001" |
| `nomEffet` | string | Nom de l'effet | "Somnolence" |
| `description` | string | Description détaillée | "Fatigue excessive..." |
| `gravitéEffet` | enum | Niveau de gravité | "Mineure" |
| `fréquence` | enum | Fréquence d'apparition | "Fréquent" |
| `délaiApparition` | integer | Délai en heures/jours | 2 |
| `duréeTypique` | integer | Durée en jours | 4 |
| `réversible` | boolean | Si réversible | true |
| `nécessiteArrêtTraitement` | boolean | Si arrêt nécessaire | false |
| `symptomesAssociés` | string | Symptômes liés | "Fatigue, baisse de concentration" |

### Gravité (Enum)
- **Mineure**: Inconfort léger, pas de danger
- **Modérée**: Gêne significative, surveillance requise
- **Sévère**: Danger potentiel, intervention nécessaire
- **Critique**: Danger immédiat, urgence médicale

### Fréquence (Enum)
- **Très rare**: < 0.01%
- **Rare**: 0.01% - 0.1%
- **Occasionnel**: 0.1% - 1%
- **Fréquent**: 1% - 10%
- **Très fréquent**: > 10%

### Relations (Object Properties)

| Relation | Domaine | Range | Description |
|----------|---------|-------|-------------|
| `causéPar` | EffetSecondaire | Médicament/Traitement | Cause de l'effet |
| `affectePatient` | EffetSecondaire | Patient | Patients affectés |
| `nécessiteIntervention` | EffetSecondaire | ProfessionnelSanté | Intervention requise |
| `peutConduireA` | EffetSecondaire | Maladie | Complications possibles |

### Instances Créées

#### 1. Somnolence (ES001)
```turtle
untitled-ontology-5:Somnolence rdf:type owl:NamedIndividual ,
                                      untitled-ontology-5:EffetSecondaire ;
                             untitled-ontology-5:causéPar untitled-ontology-5:Paracétamol ;
                             untitled-ontology-5:affectePatient untitled-ontology-5:Ali ;
                             untitled-ontology-5:idEffetSecondaire "ES001" ;
                             untitled-ontology-5:nomEffet "Somnolence" ;
                             untitled-ontology-5:description "Fatigue excessive et envie de dormir" ;
                             untitled-ontology-5:gravitéEffet "Mineure" ;
                             untitled-ontology-5:fréquence "Fréquent" ;
                             untitled-ontology-5:délaiApparition 2 ;
                             untitled-ontology-5:duréeTypique 4 ;
                             untitled-ontology-5:réversible "true"^^xsd:boolean ;
                             untitled-ontology-5:nécessiteArrêtTraitement "false"^^xsd:boolean ;
                             untitled-ontology-5:symptomesAssociés "Fatigue, baisse de concentration" .
```

#### 2. Nausées Médicamenteuses (ES002)
- **Gravité**: Modérée
- **Fréquence**: Occasionnel
- **Causé par**: Amoxicilline
- **Affecte**: Fatma

#### 3. Hypoglycémie (ES003)
- **Gravité**: Sévère
- **Fréquence**: Rare
- **Causé par**: Insuline
- **Affecte**: Ahmed
- **Peut conduire à**: Complications du Diabète

---

## 📡 API Endpoints

### Organes

#### Liste tous les organes
```http
GET /api/organes
```

**Response:**
```json
{
  "count": 4,
  "organes": [
    {
      "nom": "Cœur",
      "systeme": "Cardiovasculaire",
      "fonction": "Pomper le sang dans tout le corps",
      "localisation": "Thorax, légèrement à gauche du sternum",
      "poids": 300.0,
      "maladie": "Hypertension"
    },
    ...
  ]
}
```

#### Détails d'un organe
```http
GET /api/organe/{nom}
```

**Exemple:**
```http
GET /api/organe/Coeur
```

**Response:**
```json
{
  "organe": "Coeur",
  "details": [
    {
      "nom": "Cœur",
      "systeme": "Cardiovasculaire",
      "fonction": "Pomper le sang dans tout le corps",
      "localisation": "Thorax, légèrement à gauche du sternum",
      "taille": "12 cm de longueur",
      "poids": 300.0,
      "vascularisation": "Artères coronaires, veines cardiaques",
      "innervation": "Nerf vague, nerf phrénique",
      "maladie": "Hypertension"
    }
  ]
}
```

### Effets Secondaires

#### Liste tous les effets secondaires
```http
GET /api/effets-secondaires
```

**Response:**
```json
{
  "count": 3,
  "effets": [
    {
      "nom": "Somnolence",
      "description": "Fatigue excessive et envie de dormir",
      "gravite": "Mineure",
      "frequence": "Fréquent",
      "delai": 2,
      "duree": 4,
      "reversible": true,
      "arret": false,
      "medicament": "Paracétamol",
      "patient": "Ali"
    },
    ...
  ]
}
```

#### Détails d'un effet secondaire
```http
GET /api/effet-secondaire/{nom}
```

**Exemple:**
```http
GET /api/effet-secondaire/Somnolence
```

**Response:**
```json
{
  "effet": "Somnolence",
  "details": [
    {
      "nom": "Somnolence",
      "description": "Fatigue excessive et envie de dormir",
      "gravite": "Mineure",
      "frequence": "Fréquent",
      "delai": 2,
      "duree": 4,
      "reversible": true,
      "arret": false,
      "symptomes": "Fatigue, baisse de concentration",
      "medicament": "Paracétamol",
      "patient": "Ali"
    }
  ]
}
```

---

## ❓ Questions Supportées

### 🫀 Questions sur les Organes

#### Lister tous les organes
- "Liste tous les organes"
- "Quels sont les organes disponibles?"
- "Montre-moi tous les organes"

#### Informations sur un organe spécifique
- "Quelle est la fonction du cœur?"
- "Où se situe le foie?"
- "Quel est le poids des poumons?"
- "Quel système appartient le cerveau?"
- "Quelle est la taille du cœur?"

#### Organes et maladies
- "Quels organes sont affectés par l'Asthme?"
- "Quel organe est touché par l'Hypertension?"
- "Le COVID-19 affecte quels organes?"

### 💊 Questions sur les Effets Secondaires

#### Lister tous les effets secondaires
- "Liste tous les effets secondaires"
- "Quels sont les effets indésirables?"
- "Montre-moi les réactions médicamenteuses"

#### Informations sur un effet spécifique
- "Quelle est la gravité de la Somnolence?"
- "Combien de temps dure l'Hypoglycémie?"
- "La Somnolence est-elle réversible?"
- "Faut-il arrêter le traitement pour l'Hypoglycémie?"

#### Effets et médicaments
- "Quels sont les effets secondaires du Paracétamol?"
- "L'Insuline cause quels effets secondaires?"
- "Quels médicaments causent des nausées?"

#### Effets et patients
- "Quels effets secondaires affectent Ali?"
- "Qui est affecté par l'Hypoglycémie?"
- "Quels patients ont des effets secondaires?"

---

## 🔍 Exemples de Requêtes SPARQL

### Organes

#### Liste tous les organes avec leurs systèmes
```sparql
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>

SELECT ?organe ?nom ?systeme ?fonction WHERE {
  ?organe a untitled-ontology-5:Organe .
  ?organe untitled-ontology-5:nomOrgane ?nom .
  OPTIONAL { ?organe untitled-ontology-5:système ?systeme . }
  OPTIONAL { ?organe untitled-ontology-5:fonction ?fonction . }
}
```

#### Organes affectés par une maladie
```sparql
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>

SELECT ?organe ?nom WHERE {
  ?organe a untitled-ontology-5:Organe .
  ?organe untitled-ontology-5:nomOrgane ?nom .
  ?organe untitled-ontology-5:affectéPar untitled-ontology-5:Asthme .
}
```

### Effets Secondaires

#### Liste tous les effets secondaires avec gravité
```sparql
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>

SELECT ?effet ?nom ?gravite ?medicament WHERE {
  ?effet a untitled-ontology-5:EffetSecondaire .
  ?effet untitled-ontology-5:nomEffet ?nom .
  OPTIONAL { ?effet untitled-ontology-5:gravitéEffet ?gravite . }
  OPTIONAL { ?effet untitled-ontology-5:causéPar ?medicament . }
}
```

#### Effets secondaires d'un médicament
```sparql
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>

SELECT ?effet ?nom ?gravite ?frequence WHERE {
  ?effet a untitled-ontology-5:EffetSecondaire .
  ?effet untitled-ontology-5:nomEffet ?nom .
  ?effet untitled-ontology-5:causéPar untitled-ontology-5:Paracétamol .
  OPTIONAL { ?effet untitled-ontology-5:gravitéEffet ?gravite . }
  OPTIONAL { ?effet untitled-ontology-5:fréquence ?frequence . }
}
```

---

## 🧪 Tests

### Tests manuels avec curl

#### Tester la liste des organes
```powershell
curl http://localhost:5000/api/organes
```

#### Tester les détails d'un organe
```powershell
curl http://localhost:5000/api/organe/Coeur
```

#### Tester la liste des effets secondaires
```powershell
curl http://localhost:5000/api/effets-secondaires
```

#### Tester les détails d'un effet secondaire
```powershell
curl http://localhost:5000/api/effet-secondaire/Somnolence
```

#### Recherche sémantique - Organes
```powershell
curl -X POST http://localhost:5000/api/search `
  -H "Content-Type: application/json" `
  -d '{"question": "Quelle est la fonction du cœur?"}'
```

#### Recherche sémantique - Effets secondaires
```powershell
curl -X POST http://localhost:5000/api/search `
  -H "Content-Type: application/json" `
  -d '{"question": "Quels sont les effets secondaires du Paracétamol?"}'
```

### Script de test Python

Créez un fichier `test_organes_effets.py`:

```python
import requests
import json

BASE_URL = "http://localhost:5000"

def test_organes():
    print("\n=== TEST ORGANES ===")
    
    # Liste
    response = requests.get(f"{BASE_URL}/api/organes")
    print(f"Liste organes: {response.status_code}")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    
    # Détails
    response = requests.get(f"{BASE_URL}/api/organe/Coeur")
    print(f"\nDétails Cœur: {response.status_code}")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))

def test_effets():
    print("\n=== TEST EFFETS SECONDAIRES ===")
    
    # Liste
    response = requests.get(f"{BASE_URL}/api/effets-secondaires")
    print(f"Liste effets: {response.status_code}")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    
    # Détails
    response = requests.get(f"{BASE_URL}/api/effet-secondaire/Somnolence")
    print(f"\nDétails Somnolence: {response.status_code}")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))

def test_search():
    print("\n=== TEST RECHERCHE SÉMANTIQUE ===")
    
    questions = [
        "Liste tous les organes",
        "Quelle est la fonction du cœur?",
        "Liste tous les effets secondaires",
        "Quels sont les effets du Paracétamol?"
    ]
    
    for q in questions:
        response = requests.post(
            f"{BASE_URL}/api/search",
            json={"question": q}
        )
        print(f"\nQuestion: {q}")
        print(f"Status: {response.status_code}")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))

if __name__ == "__main__":
    test_organes()
    test_effets()
    test_search()
```

---

## 📊 Statistiques

| Métrique | Valeur |
|----------|--------|
| **Organes** | 4 (Cœur, Poumons, Foie, Cerveau) |
| **Systèmes** | 4 (Cardiovasculaire, Respiratoire, Digestif, Nerveux) |
| **Effets Secondaires** | 3 (Somnolence, Nausées, Hypoglycémie) |
| **Gravités** | 3 (Mineure, Modérée, Sévère) |
| **Nouveaux Endpoints** | 4 |
| **Questions Supportées** | 30+ nouvelles questions |

---

## 🚀 Prochaines Étapes

### Extensions Possibles

1. **Plus d'organes**
   - Ajouter reins, estomac, intestins, etc.
   - Créer des sous-classes d'organes

2. **Plus d'effets secondaires**
   - Ajouter allergies, éruptions cutanées, etc.
   - Lier aux symptômes existants

3. **Relations avancées**
   - Examens médicaux pour chaque organe
   - Traitements spécifiques par organe
   - Interactions médicamenteuses

4. **Visualisation**
   - Graphiques anatomiques
   - Diagrammes de gravité des effets
   - Timeline des effets secondaires

---

**Documentation créée le 27 octobre 2025** 🎉
