# 📊 Résumé du Projet - Système de Recherche Sémantique Médicale

## 🎯 Objectif du Projet

Créer un système de recherche sémantique intelligent permettant d'interroger une ontologie médicale en **langage naturel** pour obtenir des informations sur les **médicaments** et **symptômes**.

---

## ✅ Ce qui a été réalisé

### 1. Backend Flask (Python)

#### Fichiers créés:
- **`app_medical.py`** - API REST complète avec 8 endpoints
- **`nlp_medicament_symptome.py`** - Module NLP pour transformation Question → SPARQL
- **`requirements.txt`** - Dépendances Python
- **`test_api.py`** - Suite de tests automatisés

#### Fonctionnalités:
- ✅ Transformation automatique de questions en langage naturel vers SPARQL
- ✅ Détection intelligente du type d'entité (médicament/symptôme)
- ✅ Extraction des propriétés demandées
- ✅ Exécution de requêtes SPARQL sur Fuseki
- ✅ Formatage des résultats en JSON
- ✅ Gestion des erreurs et logs détaillés

#### Endpoints API:
| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/health` | GET | Vérification de l'état |
| `/api/search` | POST | Recherche sémantique |
| `/api/medicaments` | GET | Liste tous les médicaments |
| `/api/symptomes` | GET | Liste tous les symptômes |
| `/api/medicament/<nom>` | GET | Détails d'un médicament |
| `/api/symptome/<nom>` | GET | Détails d'un symptôme |
| `/api/search-by-maladie` | POST | Recherche par maladie |

### 2. Frontend Angular

#### Fichiers créés:
- **Service**: `medical-search.service.ts` - Communication avec l'API
- **Composant Médicaments**:
  - `medicament-search.ts` - Logique
  - `medicament-search.html` - Template
  - `medicament-search.css` - Styles
- **Composant Symptômes**:
  - `symptome-search.ts` - Logique
  - `symptome-search.html` - Template
  - `symptome-search.css` - Styles
- **Routes**: `app.routes.ts` - Navigation mise à jour
- **Navigation**: `app.html` et `app.css` - Menu amélioré

#### Fonctionnalités:
- ✅ Interface moderne et responsive
- ✅ Barre de recherche avec suggestions
- ✅ Affichage des résultats en cartes
- ✅ Grille de médicaments/symptômes cliquables
- ✅ Modal de détails
- ✅ Gestion des erreurs
- ✅ Loading states
- ✅ Navigation fluide entre les pages

### 3. Documentation

#### Fichiers créés:
- **`README_MEDICAL_SEARCH.md`** - Documentation complète (architecture, installation, utilisation)
- **`QUICK_START.md`** - Guide de démarrage rapide en 5 minutes
- **`PROJET_RESUME.md`** - Ce fichier (résumé du projet)

---

## 🔬 Technologies Utilisées

### Backend
- **Flask** 3.0.0 - Framework web Python
- **SPARQLWrapper** 2.0.0 - Client SPARQL
- **SpaCy** 3.7.2 - NLP (modèle français `fr_core_news_md`)
- **Unidecode** 1.3.7 - Normalisation de texte
- **RDFLib** 7.0.0 - Manipulation RDF
- **Flask-CORS** 4.0.0 - Gestion CORS

### Frontend
- **Angular** 18+ - Framework frontend
- **TypeScript** - Langage typé
- **RxJS** - Programmation réactive
- **HTML5/CSS3** - Interface utilisateur

### Infrastructure
- **Apache Jena Fuseki** - Serveur SPARQL
- **OWL** - Ontologie Web
- **SPARQL** - Langage de requête

---

## 📈 Flux de Données

```
1. Utilisateur pose une question en français
   ↓
2. Angular envoie la question à Flask (POST /api/search)
   ↓
3. Module NLP analyse la question:
   - Détecte le type (médicament/symptôme)
   - Extrait les entités nommées
   - Identifie les propriétés demandées
   ↓
4. Construction de la requête SPARQL
   ↓
5. Exécution sur Fuseki
   ↓
6. Formatage des résultats en JSON
   ↓
7. Affichage dans l'interface Angular
```

---

## 🎨 Exemples de Questions Supportées

### Médicaments
- "Quel est le dosage du Paracétamol?"
- "Quels médicaments traitent la Grippe?"
- "Liste tous les médicaments"
- "Quelle est la durée du traitement Insuline?"
- "Quel est l'impact environnemental du Paracétamol?"

### Symptômes
- "Qui présente le symptôme Fièvre?"
- "Liste tous les symptômes"
- "Quels symptômes indiquent la Grippe?"
- "Quels patients ont de la Toux?"

---

## 🗂️ Structure de l'Ontologie

### Classes Principales
- **Médicament** (sous-classe de Traitement)
  - Propriétés: `aNomT`, `dosage`, `duréeTraitement`
  - Relations: `traite` → Maladie

- **Symptôme**
  - Propriétés: `aNomS`
  - Relations: `présente` ← Patient, `aSymptôme` ← Maladie

### Instances Exemple
- **Médicaments**: Paracétamol, Insuline, InfusionThym
- **Symptômes**: Fièvre, Toux
- **Maladies**: Grippe, Diabète
- **Patients**: Ali, Lina, Said

---

## 🚀 Comment Démarrer

### Installation Rapide (5 minutes)

```powershell
# 1. Backend
cd Projet-webSemantique
python -m venv venv
.\venv\Scripts\Activate
pip install -r requirements.txt
python -m spacy download fr_core_news_md

# 2. Fuseki
# Télécharger, extraire et lancer fuseki-server.bat
# Créer dataset "myDataset" et charger ontology.ttl

# 3. Frontend
cd WebSemantique-app
npm install
```

### Lancement (3 terminaux)

```powershell
# Terminal 1: Fuseki
.\fuseki-server.bat

# Terminal 2: Backend
cd Projet-webSemantique
.\venv\Scripts\Activate
python app_medical.py

# Terminal 3: Frontend
cd WebSemantique-app
ng serve
```

### Accès
- Frontend: http://localhost:4200
- Backend: http://localhost:5000
- Fuseki: http://localhost:3030

---

## 🧪 Tests

### Tester l'API
```powershell
cd Projet-webSemantique
python test_api.py
```

### Tester manuellement
```powershell
# Health check
curl http://localhost:5000/health

# Recherche
curl -X POST http://localhost:5000/api/search ^
  -H "Content-Type: application/json" ^
  -d "{\"question\": \"Liste tous les médicaments\"}"
```

---

## 📊 Statistiques du Projet

### Code Backend
- **3 fichiers Python** principaux
- **~500 lignes** de code
- **8 endpoints** API REST
- **2 types d'entités** gérées (médicaments, symptômes)

### Code Frontend
- **3 composants** Angular
- **1 service** HTTP
- **~600 lignes** de TypeScript
- **~800 lignes** de CSS
- **Interface responsive** (mobile/desktop)

### Documentation
- **3 fichiers** de documentation
- **~1000 lignes** de documentation
- **Exemples** et tutoriels inclus

---

## 🎯 Points Forts du Projet

1. **Architecture modulaire** - Backend et frontend séparés
2. **NLP intelligent** - Transformation automatique Question → SPARQL
3. **Interface moderne** - Design professionnel et responsive
4. **Documentation complète** - Guides d'installation et d'utilisation
5. **Tests automatisés** - Suite de tests pour l'API
6. **Gestion d'erreurs** - Messages clairs et logs détaillés
7. **Extensible** - Facile d'ajouter de nouvelles entités

---

## 🔮 Améliorations Possibles

### Court terme
- [ ] Ajouter plus d'exemples de questions
- [ ] Améliorer la détection NLP avec plus de synonymes
- [ ] Ajouter des graphiques de visualisation
- [ ] Implémenter la pagination des résultats

### Moyen terme
- [ ] Intégrer d'autres entités (Patient, Maladie, etc.)
- [ ] Ajouter l'authentification utilisateur
- [ ] Créer un tableau de bord statistique
- [ ] Exporter les résultats en PDF/Excel

### Long terme
- [ ] Utiliser un modèle IA plus avancé (GPT, BERT)
- [ ] Ajouter la recherche vocale
- [ ] Créer une application mobile
- [ ] Système de recommandation intelligent

---

## 👥 Contribution au Projet d'Équipe

Ce module s'intègre parfaitement dans le projet global:

- **Yosr**: Médicament & Symptôme ✅ (Ce module)
- **Moataz**: Traitement & Maladie (peut utiliser les mêmes patterns)
- **Kenza**: Patient & ExamenMedical (peut réutiliser les composants)
- **Amir**: ImpactEnvironnemental & Environnement
- **Liwa**: Médecin & Consultation
- **Rania**: Organe & EffetSecondaire

### Réutilisabilité
- Le module NLP peut être adapté pour d'autres entités
- Les composants Angular peuvent servir de template
- L'architecture API REST est extensible
- La documentation sert de guide pour les autres modules

---

## 📝 Checklist de Validation

### Backend
- [x] API Flask fonctionnelle
- [x] Module NLP opérationnel
- [x] Connexion Fuseki établie
- [x] Endpoints testés
- [x] Gestion d'erreurs implémentée
- [x] Logs détaillés

### Frontend
- [x] Composants Angular créés
- [x] Service HTTP fonctionnel
- [x] Interface responsive
- [x] Navigation fluide
- [x] Gestion des états (loading, error)
- [x] Design moderne

### Documentation
- [x] README complet
- [x] Guide de démarrage rapide
- [x] Exemples d'utilisation
- [x] Architecture documentée
- [x] Tests documentés

### Tests
- [x] Script de tests créé
- [x] Tests API fonctionnels
- [x] Exemples de requêtes fournis

---

## 🎓 Compétences Démontrées

### Techniques
- Développement d'API REST avec Flask
- Traitement du langage naturel (NLP) avec SpaCy
- Requêtes SPARQL sur ontologies OWL
- Développement frontend avec Angular
- Architecture client-serveur
- Gestion de bases de données sémantiques

### Méthodologiques
- Documentation technique complète
- Tests automatisés
- Architecture modulaire
- Gestion de projet
- Résolution de problèmes

---

## 📞 Support

Pour toute question ou problème:
1. Consulter `README_MEDICAL_SEARCH.md`
2. Consulter `QUICK_START.md`
3. Vérifier les logs de l'API Flask
4. Tester avec `test_api.py`

---

**Projet réalisé dans le cadre du cours de Web Sémantique**
**Date**: Octobre 2025
**Statut**: ✅ Complet et fonctionnel
