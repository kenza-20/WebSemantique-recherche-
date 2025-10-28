# 🏥 Système de Recherche Sémantique Médicale

## 📋 Description du Projet

Système de recherche sémantique intelligent pour la gestion des **médicaments** et **symptômes** basé sur une ontologie OWL. Le système permet de poser des questions en langage naturel qui sont automatiquement transformées en requêtes SPARQL.

### 🎯 Fonctionnalités Principales

- ✅ **Recherche sémantique** de médicaments et symptômes en langage naturel
- ✅ **Transformation automatique** Question → SPARQL via NLP (SpaCy)
- ✅ **Interface moderne** Angular avec design responsive
- ✅ **API REST** Flask pour l'interrogation de l'ontologie
- ✅ **Serveur SPARQL** Fuseki pour le stockage des données RDF

---

## 🏗️ Architecture du Système

```
┌─────────────┐      Question       ┌─────────┐     SPARQL      ┌─────────┐
│   Angular   │ ──────────────────> │  Flask  │ ──────────────> │ Fuseki  │
│  Frontend   │                     │   API   │                 │ SPARQL  │
│             │ <────────────────── │   NLP   │ <────────────── │ Server  │
└─────────────┘      JSON           └─────────┘     Results     └─────────┘
                                          │
                                          ▼
                                    ┌──────────┐
                                    │ Ontology │
                                    │   OWL    │
                                    └──────────┘
```

---

## 📁 Structure des Fichiers

### Backend (Python/Flask)
```
Projet-webSemantique/
├── app_medical.py              # API Flask principale
├── nlp_medicament_symptome.py  # Module NLP pour transformation Question→SPARQL
├── ontology.ttl                # Ontologie OWL
├── requirements.txt            # Dépendances Python
└── config.py                   # Configuration
```

### Frontend (Angular)
```
WebSemantique-app/src/app/
├── services/
│   └── medical-search.service.ts    # Service HTTP pour l'API
├── medicament-search/
│   ├── medicament-search.ts         # Composant recherche médicaments
│   ├── medicament-search.html       # Template
│   └── medicament-search.css        # Styles
├── symptome-search/
│   ├── symptome-search.ts           # Composant recherche symptômes
│   ├── symptome-search.html         # Template
│   └── symptome-search.css          # Styles
└── app.routes.ts                    # Routes Angular
```

---

## 🚀 Installation et Démarrage

### Prérequis

- **Python 3.8+**
- **Node.js 18+** et npm
- **Apache Jena Fuseki** (serveur SPARQL)
- **Angular CLI** (`npm install -g @angular/cli`)

### Étape 1: Configuration du Backend

```powershell
# Se placer dans le dossier backend
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\Projet-webSemantique

# Créer un environnement virtuel Python
python -m venv venv

# Activer l'environnement virtuel
.\venv\Scripts\Activate

# Installer les dépendances
pip install -r requirements.txt

# Télécharger le modèle SpaCy français
python -m spacy download fr_core_news_md
```

### Étape 2: Démarrer Fuseki

```powershell
# Télécharger Fuseki depuis: https://jena.apache.org/download/
# Extraire et lancer:
cd apache-jena-fuseki-x.x.x
.\fuseki-server.bat

# Accéder à l'interface web: http://localhost:3030
# Créer un dataset nommé "myDataset"
# Charger le fichier ontology.ttl dans le dataset
```

### Étape 3: Démarrer le Backend Flask

```powershell
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\Projet-webSemantique

# Activer l'environnement virtuel si pas déjà fait
.\venv\Scripts\Activate

# Lancer l'API
python app_medical.py

# L'API sera disponible sur: http://localhost:5000
```

### Étape 4: Démarrer le Frontend Angular

```powershell
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\WebSemantique-app

# Installer les dépendances (première fois seulement)
npm install

# Lancer le serveur de développement
ng serve

# L'application sera disponible sur: http://localhost:4200
```

---

## 🔍 Utilisation

### Exemples de Questions pour Médicaments

- "Quel est le dosage du Paracétamol?"
- "Quels médicaments traitent la Grippe?"
- "Liste tous les médicaments"
- "Quelle est la durée du traitement Insuline?"

### Exemples de Questions pour Symptômes

- "Qui présente le symptôme Fièvre?"
- "Liste tous les symptômes"
- "Quels symptômes indiquent la Grippe?"
- "Quels patients ont de la Toux?"

---

## 🔧 API Endpoints

### Backend Flask (Port 5000)

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/health` | GET | Vérification de l'état de l'API |
| `/api/search` | POST | Recherche sémantique générale |
| `/api/medicaments` | GET | Liste tous les médicaments |
| `/api/symptomes` | GET | Liste tous les symptômes |
| `/api/medicament/<nom>` | GET | Détails d'un médicament |
| `/api/symptome/<nom>` | GET | Détails d'un symptôme |
| `/api/search-by-maladie` | POST | Recherche par maladie |

### Exemple de Requête

```javascript
// Recherche sémantique
POST http://localhost:5000/api/search
Content-Type: application/json

{
  "question": "Quel est le dosage du Paracétamol?"
}
```

### Exemple de Réponse

```json
{
  "question": "Quel est le dosage du Paracétamol?",
  "entity_type": "medicament",
  "entities": ["Paracétamol"],
  "total_results": 1,
  "results": [
    {
      "count": 1,
      "entity_type": "medicament",
      "results": [
        {
          "dosage": "3",
          "nom": "Paracétamol"
        }
      ]
    }
  ]
}
```

---

## 🧪 Tests

### Tester le module NLP

```powershell
cd Projet-webSemantique
python nlp_medicament_symptome.py
```

### Tester l'API Flask

```powershell
# Vérifier la santé de l'API
curl http://localhost:5000/health

# Tester une recherche
curl -X POST http://localhost:5000/api/search ^
  -H "Content-Type: application/json" ^
  -d "{\"question\": \"Liste tous les médicaments\"}"
```

---

## 📊 Structure de l'Ontologie

### Classes Principales

- **Médicament** (sous-classe de Traitement)
  - Properties: `aNomT`, `dosage`, `duréeTraitement`
  - Relations: `traite` → Maladie, `aImpact` → ImpactEnvironnemental

- **Symptôme**
  - Properties: `aNomS`
  - Relations: `présente` ← Patient, `aSymptôme` ← Maladie

### Instances Exemple

**Médicaments:**
- Paracétamol (traite: Grippe, dosage: 3, durée: 15 jours)
- Insuline (traite: Diabète, dosage: 2, durée: 15 jours)
- InfusionThym (thérapie naturelle, dosage: 1, durée: 7 jours)

**Symptômes:**
- Fièvre
- Toux

---

## 🎨 Interface Utilisateur

### Page Médicaments (`/medicaments`)
- Barre de recherche sémantique
- Exemples de questions cliquables
- Grille de médicaments disponibles
- Modal de détails pour chaque médicament

### Page Symptômes (`/symptomes`)
- Recherche sémantique de symptômes
- Liste des symptômes disponibles
- Affichage des patients et maladies associés

---

## 🛠️ Technologies Utilisées

### Backend
- **Flask** 3.0.0 - Framework web Python
- **SPARQLWrapper** 2.0.0 - Client SPARQL
- **SpaCy** 3.7.2 - Traitement du langage naturel
- **RDFLib** 7.0.0 - Manipulation RDF

### Frontend
- **Angular** 18+ - Framework frontend
- **TypeScript** - Langage typé
- **RxJS** - Programmation réactive

### Ontologie
- **OWL** - Web Ontology Language
- **SPARQL** - Langage de requête RDF
- **Fuseki** - Serveur SPARQL Apache Jena

---

## 🐛 Dépannage

### Problème: Fuseki ne démarre pas
**Solution:** Vérifier que Java est installé (`java -version`) et que le port 3030 est libre.

### Problème: Erreur CORS dans Angular
**Solution:** Vérifier que Flask CORS est activé dans `app_medical.py`.

### Problème: Module SpaCy non trouvé
**Solution:** Télécharger le modèle français:
```powershell
python -m spacy download fr_core_news_md
```

### Problème: Erreurs TypeScript dans Angular
**Solution:** Ces erreurs sont normales avant compilation. Lancer `ng serve` pour compiler.

---

## 📝 Notes Importantes

1. **Fuseki doit être lancé AVANT le backend Flask**
2. **L'ontologie doit être chargée dans Fuseki** avec le nom de dataset "myDataset"
3. **Le modèle SpaCy français** doit être téléchargé avant utilisation
4. **Les ports par défaut** sont:
   - Fuseki: 3030
   - Flask: 5000
   - Angular: 4200

---

## 👥 Équipe du Projet

- **Yosr** - Médicament & Symptôme
- **Moataz** - Traitement & Maladie
- **Kenza** - Patient & ExamenMedical
- **Amir** - ImpactEnvironnemental & Environnement
- **Liwa** - Médecin & Consultation
- **Rania** - Organe & EffetSecondaire

---

## 📚 Ressources

- [Documentation Apache Jena Fuseki](https://jena.apache.org/documentation/fuseki2/)
- [SpaCy Documentation](https://spacy.io/usage)
- [SPARQL Query Language](https://www.w3.org/TR/sparql11-query/)
- [Angular Documentation](https://angular.io/docs)
- [Flask Documentation](https://flask.palletsprojects.com/)

---

## ✅ Checklist de Démarrage

- [ ] Python 3.8+ installé
- [ ] Node.js 18+ installé
- [ ] Fuseki téléchargé et extrait
- [ ] Environnement virtuel Python créé
- [ ] Dépendances Python installées (`pip install -r requirements.txt`)
- [ ] Modèle SpaCy téléchargé (`python -m spacy download fr_core_news_md`)
- [ ] Fuseki démarré et dataset créé
- [ ] Ontologie chargée dans Fuseki
- [ ] Backend Flask démarré
- [ ] Dépendances Angular installées (`npm install`)
- [ ] Frontend Angular démarré (`ng serve`)
- [ ] Accès à http://localhost:4200 ✨

---

**Bon développement! 🚀**
