# 📊 Présentation PowerPoint - Projet Web Sémantique Médical
## Contenu des Diapositives (30 slides)

---

## 🎯 SLIDE 1 - Page de Titre
**Titre:** Système de Recherche Sémantique Médical

**Sous-titre:** Application Web basée sur les Technologies du Web Sémantique

**Informations:**
- Module: Web Sémantique - Validation Finale
- Année Universitaire: 2024-2025
- Présenté par: [Votre Nom]
- Encadré par: [Nom du Professeur]

**Visuel:** Logo médical + icône ontologie

---

## 📋 SLIDE 2 - Plan de la Présentation

**Contenu:**
1. Introduction et Contexte
2. Thématique Choisie
3. Ontologie Modélisée
4. Requêtes SPARQL
5. Technologies Utilisées
6. Architecture de l'Application
7. Démonstration
8. Conclusion et Perspectives

---

## 🎯 SLIDE 3 - Introduction

**Problématique:**
- Difficulté d'accès à l'information médicale structurée
- Besoin de recherche intelligente dans le domaine médical
- Manque d'interopérabilité entre systèmes de santé

**Objectif du Projet:**
Développer un système de recherche sémantique permettant d'interroger une base de connaissances médicales en langage naturel

**Bénéfices:**
- Recherche intuitive pour les professionnels de santé
- Accès rapide aux informations médicales
- Inférences automatiques grâce à l'ontologie

---

## 🏥 SLIDE 4 - Thématique Choisie

**Domaine:** Système de Santé et Médecine

**Périmètre:**
- Gestion des médicaments et traitements
- Suivi des symptômes et maladies
- Dossiers patients
- Consultations médicales
- Médecins et spécialités
- Organes et effets secondaires

**Justification:**
- Domaine riche en relations complexes
- Besoin réel d'interopérabilité
- Impact direct sur la santé publique

---

## 📊 SLIDE 5 - Vue d'Ensemble de l'Ontologie

**Statistiques Clés:**
- **8 Classes Principales**
- **42 Instances**
- **24 Object Properties**
- **61 Data Properties**
- **Namespace:** untitled-ontology-5

**Hiérarchie:**
```
Thing
├── Médicament (Chimique, Biologique, Phytothérapie)
├── Symptôme
├── Patient (Adulte, Enfant)
├── Maladie
├── Organe
├── EffetSecondaire
├── Médecin (Généraliste, Spécialiste)
└── Consultation
```

---

## 💊 SLIDE 6 - Classe Médicament

**Propriétés de Données (13):**
- idMedicament, nomCommercial, principeActif
- forme, dosageStandard, concentration
- fabricant, paysOrigine, dateExpiration
- prix, remboursable, prescriptionObligatoire

**Propriétés d'Objets (5):**
- traite → Maladie
- provoqueEffetSecondaire → EffetSecondaire
- utiliséDans → Traitement
- interagitAvec → Médicament
- contreindiqueAvec → Maladie

**Instances (8):**
Paracétamol, Insuline, Amoxicilline, Ventoline, Metformine, Ibuprofène, Doliprane, InfusionThym

---

## 🩺 SLIDE 7 - Classe Symptôme

**Propriétés de Données (10):**
- idSymptome, nomSymptome, descriptionSymptome
- intensité, durée, fréquenceSymptome
- typeSymptome, localisationSymptome
- evolutionTypique, impactQualiteVie

**Propriétés d'Objets (4):**
- indiquePresenceDe → Maladie
- observéPar → Patient
- évaluéPar → Médecin
- nécessiteExamen → ExamenMedical

**Instances (8):**
Fièvre, Toux, MauxDeTête, Fatigue, Essoufflement, DouleurThoracique, Nausées, DouleurGorge

---

## 👤 SLIDE 8 - Classe Patient

**Propriétés de Données (12):**
- idPatient, aNom, aSexe, âgePatient
- dateNaissance, adressePatient
- telephonePatient, emailPatient
- numeroSecuriteSociale, groupeSanguin
- poids, taille, allergies
- antecedentsMedicaux, traitementEnCours

**Propriétés d'Objets (2):**
- présente → Symptôme
- souffreDe → Maladie

**Instances (6):**
Ali, Fatma, Ahmed, Said, Lina, Karim

---

## 👨‍⚕️ SLIDE 9 - Classe Médecin

**Propriétés de Données (14):**
- nomMedecin, prenomMedecin, spécialité
- numeroOrdre, numeroLicence
- annéesExpérience, diplome, universitéDiplome
- telephoneMedecin, emailMedecin
- horairesConsultation, tarifConsultation
- conventionné

**Propriétés d'Objets (5):**
- soigne → Patient
- diagnostique → Maladie
- prescrit → Médicament
- effectueConsultation → Consultation
- ordonneExamen → ExamenMedical

**Instances (3):**
Dr_Benali (Endocrinologue), Dr_Karim (Généraliste), DrMartin (Pneumologue)

---

## 📋 SLIDE 10 - Classe Consultation

**Propriétés de Données (13):**
- dateConsultation, heureDebut, duree
- typeConsultation, motifConsultation
- diagnostic, notesConsultation
- prixConsultation, urgence
- ordonnanceEmise

**Propriétés d'Objets (6):**
- effectuéePar → Médecin
- concernePatient → Patient
- diagnostiqueMaladie → Maladie
- identifieSymptome → Symptôme
- prescritTraitement → Traitement
- recommandeExamen → ExamenMedical

**Instances (3):**
Consultation001 (Première visite), Consultation002 (Suivi), Consultation003 (Urgence)

---

## 🦠 SLIDE 11 - Classes Maladie et Organe

**Classe Maladie:**
- Propriétés: aNomT, description, gravité, contagieux
- Relations: aSymptôme, affecteOrgane, traitéPar
- Instances: Grippe, Asthme, Diabète, Hypertension, Migraine, Angine, COVID19

**Classe Organe:**
- Propriétés: idOrgane, nomOrgane, fonction, localisation
- Relations: affectéPar, examinéPar
- Instances: Coeur, Poumons, Foie, Cerveau

**Classe EffetSecondaire:**
- Propriétés: nomEffet, gravité, fréquence
- Relations: affecteOrgane, provoquéPar
- Instances: Somnolence, Hypoglycémie, NauséesMédicament

---

## 🔗 SLIDE 12 - Relations Principales (1/2)

**Relations Médicament-Maladie:**
```
Paracétamol → traite → Grippe
Ventoline → traite → Asthme
Metformine → traite → Diabète
Amoxicilline → traite → Angine
Ibuprofène → traite → Migraine
```

**Relations Maladie-Symptôme:**
```
Grippe → aSymptôme → Fièvre, MauxDeTête
Asthme → aSymptôme → Toux, Essoufflement, DouleurThoracique
Diabète → aSymptôme → Fatigue
Hypertension → aSymptôme → MauxDeTête, Fatigue
Migraine → aSymptôme → MauxDeTête, Nausées
```

---

## 🔗 SLIDE 13 - Relations Principales (2/2)

**Relations Patient-Maladie-Symptôme:**
```
Ali → souffreDe → Grippe
Ali → présente → Fièvre, MauxDeTête

Fatma → souffreDe → Asthme
Fatma → présente → Toux, Essoufflement, DouleurThoracique

Ahmed → souffreDe → Diabète
Ahmed → présente → Fatigue
```

**Relations Médecin-Patient:**
```
Dr_Benali → soigne → Ahmed
Dr_Karim → soigne → Ali
DrMartin → soigne → Fatma
```

---

## 🔍 SLIDE 14 - Requêtes SPARQL - Types

**4 Types de Requêtes Implémentées:**

1. **Requêtes Spécifiques**
   - Recherche d'une entité précise
   - Ex: "Quel est le tarif du Dr Benali?"

2. **Requêtes de Liste**
   - Liste toutes les entités d'un type
   - Ex: "Liste tous les médecins"

3. **Requêtes Inversées**
   - Recherche par relation inverse
   - Ex: "Quels médicaments traitent la Grippe?"

4. **Requêtes Complexes**
   - Combinaison de plusieurs critères
   - Ex: "Quels patients souffrent d'Asthme?"

---

## 🔍 SLIDE 15 - Exemple Requête SPARQL #1

**Question:** "Quelle est la spécialité du Dr Benali?"

**Requête SPARQL Générée:**
```sparql
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?specialite WHERE {
  untitled-ontology-5:Dr_Benali untitled-ontology-5:spécialité ?specialite .
}
```

**Résultat:**
- Spécialité: Endocrinologue

---

## 🔍 SLIDE 16 - Exemple Requête SPARQL #2

**Question:** "Quels médicaments traitent le Diabète?"

**Requête SPARQL Générée:**
```sparql
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>

SELECT ?medicament ?nom WHERE {
  ?medicament a ?cls .
  ?cls rdfs:subClassOf* untitled-ontology-5:Médicament .
  ?medicament untitled-ontology-5:traite untitled-ontology-5:Diabète .
  ?medicament untitled-ontology-5:aNomT ?nom .
}
```

**Résultat:**
- Metformine
- Insuline

---

## 🔍 SLIDE 17 - Exemple Requête SPARQL #3

**Question:** "Qui soigne Ali?"

**Requête SPARQL Générée:**
```sparql
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>

SELECT ?medecin ?nom ?prenom WHERE {
  ?medecin a untitled-ontology-5:Médecin .
  ?medecin untitled-ontology-5:soigne untitled-ontology-5:Ali .
  OPTIONAL { ?medecin untitled-ontology-5:nomMedecin ?nom . }
  OPTIONAL { ?medecin untitled-ontology-5:prenomMedecin ?prenom . }
}
```

**Résultat:**
- Dr_Karim (Sami Karim)

---

## 🔍 SLIDE 18 - Exemple Requête SPARQL #4

**Question:** "Quels sont les symptômes de l'Asthme?"

**Requête SPARQL Générée:**
```sparql
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>

SELECT ?symptome ?nom WHERE {
  untitled-ontology-5:Asthme untitled-ontology-5:aSymptôme ?symptome .
  ?symptome untitled-ontology-5:aNomS ?nom .
}
```

**Résultat:**
- Toux
- Essoufflement
- DouleurThoracique

---

## 💻 SLIDE 19 - Technologies Utilisées - Backend

**Triple Store:**
- **Apache Jena Fuseki 5.2.0**
- Base de données RDF
- Endpoint SPARQL
- Port: 3030

**Backend API:**
- **Python 3.11**
- **Flask** - Framework web
- **Flask-CORS** - Gestion CORS
- **SPARQLWrapper** - Requêtes SPARQL
- Port: 5000

**Traitement NLP:**
- **spaCy** - Analyse linguistique
- **unidecode** - Normalisation texte
- Module personnalisé: nlp_medicament_symptome.py

---

## 💻 SLIDE 20 - Technologies Utilisées - Frontend

**Framework:**
- **Angular 18**
- TypeScript
- Standalone Components

**Bibliothèques:**
- **RxJS** - Programmation réactive
- **HttpClient** - Requêtes HTTP
- **FormsModule** - Gestion formulaires
- **CommonModule** - Directives Angular

**Styling:**
- CSS3 personnalisé
- Design responsive
- Animations et transitions

**Serveur de Développement:**
- Port: 4200
- Live reload

---

## 💻 SLIDE 21 - Technologies Utilisées - Ontologie

**Langage:**
- **OWL 2** (Web Ontology Language)
- **RDF/Turtle** (.ttl)

**Outils de Modélisation:**
- Protégé (recommandé)
- Éditeur de texte

**Standards W3C:**
- RDF (Resource Description Framework)
- RDFS (RDF Schema)
- OWL (Web Ontology Language)
- SPARQL (Query Language)

**Raisonnement:**
- Inférences automatiques
- Validation de cohérence

---

## 🏗️ SLIDE 22 - Architecture de l'Application (1/2)

**Architecture 3-Tiers:**

```
┌─────────────────────────────────────┐
│     COUCHE PRÉSENTATION             │
│   (Angular Frontend - Port 4200)    │
│  - 8 Composants de recherche        │
│  - Interface utilisateur intuitive  │
└──────────────┬──────────────────────┘
               │ HTTP/JSON
┌──────────────▼──────────────────────┐
│     COUCHE MÉTIER                   │
│   (Flask Backend - Port 5000)       │
│  - 15 Endpoints REST API            │
│  - Module NLP (traitement questions)│
│  - Génération requêtes SPARQL       │
└──────────────┬──────────────────────┘
               │ SPARQL
┌──────────────▼──────────────────────┐
│     COUCHE DONNÉES                  │
│   (Fuseki Triple Store - Port 3030) │
│  - Base RDF (ontology.ttl)          │
│  - Moteur d'inférence               │
└─────────────────────────────────────┘
```

---

## 🏗️ SLIDE 23 - Architecture de l'Application (2/2)

**Flux de Traitement d'une Question:**

1. **Utilisateur** saisit une question en langage naturel
   → Ex: "Quelle est la spécialité du Dr Benali?"

2. **Frontend Angular** envoie la question au backend
   → POST /ask avec JSON

3. **Module NLP** analyse la question:
   - Détecte le type d'entité (médecin)
   - Extrait le nom (Dr_Benali)
   - Identifie la propriété (spécialité)

4. **Générateur SPARQL** construit la requête

5. **Backend** exécute la requête sur **Fuseki**

6. **Fuseki** retourne les résultats RDF

7. **Backend** formate en JSON

8. **Frontend** affiche les résultats

---

## 📡 SLIDE 24 - Endpoints API (15 endpoints)

**Médicaments:**
- GET /api/medicaments
- GET /api/medicament/<nom>

**Symptômes:**
- GET /api/symptomes
- GET /api/symptome/<nom>

**Patients:**
- GET /api/patients
- GET /api/patient/<nom>

**Médecins:**
- GET /api/medecins
- GET /api/medecin/<nom>

**Consultations:**
- GET /api/consultations
- GET /api/consultation/<id>

**Organes & Effets:**
- GET /api/organes
- GET /api/organe/<nom>
- GET /api/effets-secondaires

**Recherche Sémantique:**
- POST /api/search
- POST /ask

---

## 🎨 SLIDE 25 - Interface Utilisateur

**8 Sections de Recherche:**

1. **💊 Médicaments** - Recherche de médicaments et traitements
2. **🩺 Symptômes** - Exploration des symptômes
3. **👤 Patients** - Dossiers patients
4. **👨‍⚕️ Médecins** - Annuaire des praticiens
5. **📋 Consultations** - Historique des consultations
6. **🫀 Organes** - Informations anatomiques
7. **⚠️ Effets Secondaires** - Base d'effets indésirables
8. **⚙️ Admin** - Recherche sémantique avancée

**Fonctionnalités:**
- Recherche en temps réel
- Questions prédéfinies
- Affichage détaillé
- Design responsive

---

## 🎨 SLIDE 26 - Captures d'Écran Interface

**Page d'Accueil - Médicaments:**
- Liste des médicaments avec cartes colorées
- Filtrage par nom, principe actif
- Badges: Remboursable, Prescription obligatoire
- Vue détaillée avec toutes les propriétés

**Page Médecins:**
- Cartes par spécialité (couleurs différentes)
- Informations: Expérience, tarif, horaires
- Badge conventionné
- Contact direct (téléphone, email)

**Page Recherche Sémantique:**
- Barre de recherche en langage naturel
- Questions d'exemple cliquables
- Résultats structurés par entité
- Affichage des propriétés demandées

---

## 🎯 SLIDE 27 - Module NLP - Fonctionnalités

**Détection d'Entité:**
- Analyse des mots-clés
- Identification du type (médicament, symptôme, patient, médecin, etc.)
- Priorité aux préfixes (Dr, Docteur)

**Extraction de Noms:**
- Reconnaissance des entités nommées
- Mapping vers l'ontologie
- Gestion des variantes (Dr Benali, Dr_Benali, Benali)

**Détection de Propriétés:**
- 90+ synonymes par propriété
- Normalisation du texte (unidecode)
- Support multilingue (français)

**Génération SPARQL:**
- Construction automatique de requêtes
- Gestion des OPTIONAL
- Support des relations inverses

---

## 📊 SLIDE 28 - Statistiques du Projet

**Code Source:**
- **Ontologie:** 1,700+ lignes (ontology.ttl)
- **Backend:** 1,200+ lignes (app_medical.py, nlp_medicament_symptome.py)
- **Frontend:** 2,500+ lignes (8 composants Angular)
- **Total:** ~5,400 lignes de code

**Base de Connaissances:**
- 8 classes principales
- 42 instances
- 24 object properties
- 61 data properties
- 150+ relations définies

**Capacités:**
- 90+ types de questions supportées
- 15 endpoints API
- 8 interfaces de recherche
- Temps de réponse: < 500ms

---

## ✅ SLIDE 29 - Démonstration en Temps Réel

**Scénarios de Démonstration:**

**Scénario 1: Recherche de Médecin**
- Question: "Quelle est la spécialité du Dr Benali?"
- Résultat attendu: Endocrinologue

**Scénario 2: Recherche de Traitement**
- Question: "Quels médicaments traitent le Diabète?"
- Résultat attendu: Metformine, Insuline

**Scénario 3: Recherche de Patient**
- Question: "Qui souffre d'Asthme?"
- Résultat attendu: Fatma

**Scénario 4: Recherche Complexe**
- Question: "Quels sont les symptômes présentés par Ali?"
- Résultat attendu: Fièvre, MauxDeTête

**Scénario 5: Information Médicament**
- Question: "Quel est le prix du Paracétamol?"
- Résultat attendu: 3.50€

---

## 🎓 SLIDE 30 - Conclusion et Perspectives

**Objectifs Atteints:**
✅ Ontologie médicale complète et cohérente
✅ Système de recherche sémantique fonctionnel
✅ Interface utilisateur intuitive
✅ Traitement du langage naturel
✅ Architecture scalable et maintenable

**Perspectives d'Amélioration:**

**Court Terme:**
- Ajouter plus d'instances (médecins, médicaments)
- Enrichir le vocabulaire NLP
- Implémenter des tests automatisés

**Moyen Terme:**
- Système de recommandation intelligent
- Gestion des ordonnances électroniques
- Intégration avec des bases de données réelles
- Module de prise de rendez-vous

**Long Terme:**
- Intelligence artificielle pour diagnostic
- Interopérabilité avec systèmes hospitaliers
- Application mobile
- Support multilingue complet

**Merci pour votre attention! Questions?**

---

## 📚 ANNEXES - Informations Complémentaires

**Ressources Utilisées:**
- W3C Standards (RDF, OWL, SPARQL)
- Documentation Apache Jena Fuseki
- Documentation Angular
- Documentation Flask

**Dépôt GitHub:**
[Lien vers le repository si disponible]

**Contact:**
[Votre email]

**Remerciements:**
- Professeur encadrant
- Équipe pédagogique
- Ressources en ligne

---

# 📝 Notes pour la Présentation Orale

## Timing Suggéré (20-30 minutes)

- **Introduction (2 min):** Slides 1-3
- **Thématique et Ontologie (8 min):** Slides 4-13
- **Requêtes SPARQL (5 min):** Slides 14-18
- **Technologies et Architecture (5 min):** Slides 19-24
- **Interface et NLP (4 min):** Slides 25-27
- **Statistiques (2 min):** Slide 28
- **Démonstration (5-10 min):** Slide 29
- **Conclusion (2 min):** Slide 30
- **Questions (5 min)**

## Conseils de Présentation

1. **Préparer la démonstration à l'avance**
   - Tester tous les scénarios
   - Avoir des captures d'écran de backup
   - Préparer des données de test

2. **Expliquer les choix techniques**
   - Pourquoi OWL/RDF?
   - Pourquoi Flask + Angular?
   - Avantages du web sémantique

3. **Montrer la valeur ajoutée**
   - Comparaison avec une base de données classique
   - Capacités d'inférence
   - Flexibilité des requêtes

4. **Anticiper les questions**
   - Performance et scalabilité
   - Sécurité des données médicales
   - Évolutions futures

## Points Clés à Mettre en Avant

✨ **Innovation:** Utilisation du web sémantique pour la santé
✨ **Complétude:** Système end-to-end fonctionnel
✨ **Qualité:** Code propre, architecture solide
✨ **Utilisabilité:** Interface intuitive, recherche en langage naturel
✨ **Extensibilité:** Facile d'ajouter de nouvelles entités

---

**Bonne présentation! 🎉**
