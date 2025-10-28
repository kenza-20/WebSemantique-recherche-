# 🏥 Guide d'Utilisation Complet - Projet Web Sémantique Médical

## 📋 Table des Matières

1. [Vue d'ensemble](#vue-densemble)
2. [Architecture](#architecture)
3. [Installation et Configuration](#installation-et-configuration)
4. [Démarrage du Projet](#démarrage-du-projet)
5. [API Endpoints](#api-endpoints)
6. [Questions Supportées](#questions-supportées)
7. [Frontend Angular](#frontend-angular)
8. [Tests et Validation](#tests-et-validation)
9. [Dépannage](#dépannage)
10. [Extensions Possibles](#extensions-possibles)

---

## 🎯 Vue d'ensemble

Ce projet implémente un **système de recherche sémantique médical** utilisant:
- **Ontologie médicale** (OWL/RDF)
- **Base de données SPARQL** (Apache Fuseki)
- **Backend Flask** avec NLP (SpaCy)
- **Frontend Angular** pour l'interface utilisateur

### Fonctionnalités principales
- ✅ Recherche sémantique en langage naturel
- ✅ Base de connaissances médicale structurée
- ✅ Support pour médicaments, symptômes, patients et maladies
- ✅ Interface web moderne et responsive
- ✅ API RESTful complète

---

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │    │    Backend       │    │   Base de       │
│   Angular       │◄──►│    Flask         │◄──►│   Données       │
│   (Port 4200)   │    │    (Port 5000)   │    │   Fuseki        │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
    ┌─────────┐            ┌─────────────┐         ┌─────────────┐
    │ NLP     │            │ SPARQL      │         │ Ontologie   │
    │ SpaCy   │            │ Wrapper     │         │ .ttl        │
    └─────────┘            └─────────────┘         └─────────────┘
```

### Flux de données
1. **Utilisateur** pose une question en langage naturel
2. **Frontend Angular** envoie la question au Backend Flask
3. **Backend NLP** transforme la question en requête SPARQL
4. **Fuseki** exécute la requête sur l'ontologie
5. **Résultats** retournés à l'utilisateur via l'interface

---

## 🛠️ Installation et Configuration

### Prérequis

| Composant | Version Requise | Installation |
|-----------|----------------|--------------|
| **Java** | JDK 17+ ou 21+ | [Télécharger Oracle JDK](https://www.oracle.com/java/technologies/downloads/) |
| **Python** | 3.11 (recommandé) | [python.org](https://www.python.org/downloads/) |
| **Node.js** | 20.19+ ou 22.12+ | [nodejs.org](https://nodejs.org/) |
| **Apache Fuseki** | 5.6.0+ | [Télécharger Jena Fuseki](https://jena.apache.org/download/) |

### Installation étape par étape

#### 1. Java (pour Fuseki)
```powershell
# Vérifier l'installation
java -version

# Si non installé, télécharger et installer JDK 17 ou 21
# Ajouter JAVA_HOME aux variables d'environnement
```

#### 2. Python et environnement virtuel
```powershell
# Créer environnement virtuel Python 3.11
python -m venv venv311

# Activer l'environnement
.\venv311\Scripts\Activate

# Mettre à jour pip
python -m pip install --upgrade pip

# Installer les dépendances
pip install -r requirements.txt
```

#### 3. Node.js et Angular
```powershell
# Vérifier Node.js
node --version
npm --version

# Installer Angular CLI
npm install -g @angular/cli

# Installer les dépendances du projet
cd WebSemantique-app
npm install
```

#### 4. Apache Fuseki
```powershell
# Décompresser apache-jena-fuseki-5.6.0.zip
# Naviguer dans le dossier
cd C:\Users\yosrk\Downloads\apache-jena-fuseki-5.6.0

# Démarrer Fuseki
.\fuseki-server.bat
```

---

## 🚀 Démarrage du Projet

### 1. Démarrer Fuseki (Base de données)
```powershell
cd C:\Users\yosrk\Downloads\apache-jena-fuseki-5.6.0
.\fuseki-server.bat
```
- **Interface web**: http://localhost:3030
- **Créer un dataset**: `myDataset`

### 2. Charger l'ontologie
1. Ouvrir http://localhost:3030
2. Cliquer sur `myDataset`
3. Aller dans "Upload data"
4. Sélectionner `Projet-webSemantique/ontology.ttl`
5. Cliquer sur "Upload"

### 3. Démarrer le Backend Flask
```powershell
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\Projet-webSemantique
.\venv311\Scripts\Activate
python app_medical.py
```
- **API disponible**: http://localhost:5000
- **Santé**: http://localhost:5000/health

### 4. Démarrer le Frontend Angular
```powershell
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\WebSemantique-app
ng serve
```
- **Application**: http://localhost:4200

---

## 📡 API Endpoints

### Santé
```http
GET /health
```

### Listes
```http
GET /api/medicaments     # Liste tous les médicaments avec détails
GET /api/symptomes       # Liste tous les symptômes avec patients/maladies
GET /api/patients        # Liste tous les patients avec symptômes/maladies
```

### Détails spécifiques
```http
GET /api/medicament/{nom}    # Détails d'un médicament
GET /api/symptome/{nom}      # Détails d'un symptôme
GET /api/patient/{nom}       # Détails d'un patient
```

### Recherche
```http
POST /api/search
Content-Type: application/json

{
  "question": "Quel est le dosage du Paracétamol?"
}
```

### Recherche par maladie
```http
POST /api/search-by-maladie
Content-Type: application/json

{
  "maladie": "Grippe"
}
```

---

## ❓ Questions Supportées

### 💊 Médicaments
- "Liste tous les médicaments"
- "Quel est le dosage du Paracétamol?"
- "Quelle est la durée du traitement Insuline?"
- "Quels médicaments traitent la Grippe?"
- "Quel médicament traite l'Asthme?"
- "Quelle est la durée du traitement Metformine?"

### 🩺 Symptômes
- "Liste tous les symptômes"
- "Qui présente le symptôme Fièvre?"
- "Qui présente le symptôme Toux?"
- "Quels sont les symptômes de l'Asthme?"
- "Quels sont les symptômes du Diabète?"

### 👥 Patients
- "Liste tous les patients"
- "Quels symptômes présente Ali?"
- "Quel âge a Fatma?"
- "De quelle maladie souffre Ahmed?"
- "Qui souffre de Diabète?"

### 🔗 Questions complexes
- "Quels médicaments peut prendre Ali?"
- "Quels patients ont de la Fièvre?"
- "Quels médicaments sont des Chimiques?"
- "Quelles maladies sont Chroniques?"

---

## 🎨 Frontend Angular

### Pages disponibles
1. **Page d'accueil** (`/`) - Introduction et navigation
2. **Recherche médicaments** (`/medicaments`) - Interface de recherche médicale
3. **Recherche symptômes** (`/symptomes`) - Interface de recherche symptômes

### Fonctionnalités
- ✅ Recherche en langage naturel
- ✅ Affichage des résultats structurés
- ✅ Modal pour les détails
- ✅ Exemples de questions
- ✅ Gestion des erreurs
- ✅ Design responsive

### Utilisation
1. Naviguer vers `/medicaments` ou `/symptomes`
2. Taper une question dans la barre de recherche
3. Cliquer sur "Rechercher" ou appuyer sur Entrée
4. Consulter les résultats dans le tableau
5. Cliquer sur un élément pour voir les détails

---

## 🧪 Tests et Validation

### Script de test complet
```powershell
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\Projet-webSemantique
.\venv311\Scripts\Activate
python test_api_complete.py
```

### Tests manuels
```powershell
# Test santé API
curl http://localhost:5000/health

# Test liste médicaments
curl http://localhost:5000/api/medicaments

# Test recherche sémantique
curl -X POST http://localhost:5000/api/search \
  -H "Content-Type: application/json" \
  -d '{"question": "Liste tous les médicaments"}'
```

### Tests dans Fuseki
```sparql
# Tester la connexion à l'ontologie
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
SELECT ?medicament ?nom WHERE {
  ?medicament a ?cls .
  ?cls rdfs:subClassOf* untitled-ontology-5:Médicament .
  ?medicament untitled-ontology-5:aNomT ?nom .
}
```

---

## 🔧 Dépannage

### Problèmes courants

#### Fuseki ne démarre pas
```powershell
# Vérifier Java
java -version

# Vérifier les variables d'environnement
echo $env:JAVA_HOME
```

#### Backend Flask ne se connecte pas à Fuseki
- Vérifier que Fuseki est bien démarré
- Vérifier que le dataset `myDataset` existe
- Vérifier que l'ontologie est bien uploadée

#### Erreur SpaCy
```powershell
# Réinstaller SpaCy
pip uninstall spacy
pip install spacy==3.7.2

# Télécharger le modèle français
python -m spacy download fr_core_news_md
```

#### Frontend Angular ne se compile pas
```powershell
# Nettoyer et réinstaller
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

### Vérification de l'état du système
```powershell
# Ports utilisés
netstat -an | findstr ":3030"  # Fuseki
netstat -an | findstr ":5000"  # Flask
netstat -an | findstr ":4200"  # Angular
```

---

## 🚀 Extensions Possibles

### Fonctionnalités à ajouter
1. **Authentification utilisateurs**
2. **Historique des recherches**
3. **Export des résultats (PDF, CSV)**
4. **Visualisation graphique de l'ontologie**
5. **Support multilingue**
6. **API GraphQL**
7. **Machine Learning pour les suggestions**

### Améliorations techniques
1. **Cache Redis** pour les requêtes fréquentes
2. **Microservices architecture**
3. **Tests automatisés (Jest, Pytest)**
4. **CI/CD avec GitHub Actions**
5. **Monitoring avec Prometheus/Grafana**

### Enrichissement des données
1. **Plus de médicaments** (base de données médicale officielle)
2. **Plus de symptômes** et maladies
3. **Relations complexes** (contre-indications, interactions)
4. **Sources externes** (API médicaments, santé publique)

---

## 📞 Support et Maintenance

### Logs et monitoring
- **Backend Flask**: Console output
- **Frontend Angular**: Browser DevTools
- **Fuseki**: Logs dans le dossier de Fuseki

### Sauvegarde des données
```powershell
# Exporter l'ontologie depuis Fuseki
curl -G http://localhost:3030/myDataset/data \
  --data-urlencode "format=TURTLE" \
  -o ontology_backup.ttl
```

### Mise à jour de l'ontologie
1. Modifier `ontology.ttl`
2. Re-uploader dans Fuseki
3. Redémarrer le backend si nécessaire

---

## 📊 Statistiques du Projet

| Métrique | Valeur |
|----------|-------|
| **Maladies** | 7 (Grippe, Diabète, Hypertension, Asthme, Migraine, COVID-19, Angine) |
| **Symptômes** | 8 (Fièvre, Toux, Maux de tête, Fatigue, Essoufflement, Douleur thoracique, Nausées, Douleur de gorge) |
| **Médicaments** | 8 (Paracétamol, Insuline, Ibuprofène, Ventoline, Amoxicilline, Doliprane, Metformine, InfusionThym) |
| **Patients** | 6 (Ali, Fatma, Ahmed, Said, Lina, +3 implicites) |
| **Questions supportées** | 40+ |
| **Endpoints API** | 8 |

---

## 🎉 Conclusion

Ce projet démontre une implémentation complète de **technologies web sémantiques** appliquées au domaine médical. Il combine:

- **Ontologie formelle** (OWL/RDF)
- **Base de données SPARQL** (Fuseki)
- **Traitement du langage naturel** (SpaCy)
- **API RESTful** (Flask)
- **Interface moderne** (Angular)

Le système est prêt pour des démonstrations, des extensions futures ou des applications réelles dans le domaine médical.

---

**Pour toute question ou problème, consultez la section [Dépannage](#dépannage) ou contactez l'équipe de développement.** 🚀
