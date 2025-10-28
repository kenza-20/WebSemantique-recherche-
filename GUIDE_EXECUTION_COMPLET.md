# 🚀 Guide Complet d'Exécution du Projet

## 📋 Table des Matières
1. [Prérequis](#prérequis)
2. [Étape 1: Démarrer Fuseki](#étape-1-démarrer-fuseki)
3. [Étape 2: Charger l'Ontologie](#étape-2-charger-lontologie)
4. [Étape 3: Démarrer le Backend Flask](#étape-3-démarrer-le-backend-flask)
5. [Étape 4: Démarrer Angular](#étape-4-démarrer-angular)
6. [Étape 5: Tester le Système](#étape-5-tester-le-système)
7. [Vérification des Données](#vérification-des-données)
8. [Résolution de Problèmes](#résolution-de-problèmes)

---

## ✅ Prérequis

Avant de commencer, vérifiez que vous avez:
- ✅ Java installé (pour Fuseki)
- ✅ Python 3.11+ installé
- ✅ Node.js et npm installés
- ✅ Apache Fuseki téléchargé

---

## 🔥 Étape 1: Démarrer Fuseki

### Windows PowerShell

```powershell
# Aller dans le dossier Fuseki
cd C:\apache-jena-fuseki-5.2.0

# Démarrer Fuseki
.\fuseki-server.bat
```

### Vérification
- Ouvrir le navigateur: **http://localhost:3030**
- Vous devriez voir l'interface Fuseki

---

## 📂 Étape 2: Charger l'Ontologie

### Option A: Via l'Interface Web (RECOMMANDÉ)

1. **Ouvrir Fuseki**: http://localhost:3030
2. **Sélectionner le dataset**: Cliquer sur `myDataset` (ou créer un nouveau)
3. **Aller dans "Upload data"**
4. **Sélectionner le fichier**:
   ```
   C:\Users\yosrk\OneDrive\Bureau\WebSemantique\Projet-webSemantique\ontology.ttl
   ```
5. **Cliquer "Upload"**
6. **Attendre** le message de succès

### Option B: Via Ligne de Commande

```powershell
cd C:\apache-jena-fuseki-5.2.0

# Charger l'ontologie
.\bin\tdbloader2.bat --loc=run/databases/myDataset "C:\Users\yosrk\OneDrive\Bureau\WebSemantique\Projet-webSemantique\ontology.ttl"
```

### ✅ Vérification des Données Chargées

Aller sur: http://localhost:3030/myDataset/query

Exécuter cette requête pour vérifier les médecins:

```sparql
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>

SELECT ?medecin ?nom ?prenom ?specialite WHERE {
  ?medecin a untitled-ontology-5:Médecin .
  OPTIONAL { ?medecin untitled-ontology-5:nomMedecin ?nom . }
  OPTIONAL { ?medecin untitled-ontology-5:prenomMedecin ?prenom . }
  OPTIONAL { ?medecin untitled-ontology-5:spécialité ?specialite . }
}
```

**Résultat attendu**: 3 médecins
- DrDupont - Jean Dupont - Médecin généraliste
- DrMartin - Sophie Martin - Cardiologue
- DrBernard - Marc Bernard - Pneumologue

---

## 🐍 Étape 3: Démarrer le Backend Flask

### 1. Activer l'environnement virtuel

```powershell
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\Projet-webSemantique

# Activer l'environnement virtuel
.\venv311\Scripts\Activate
```

Vous devriez voir `(venv311)` au début de votre ligne de commande.

### 2. Vérifier les dépendances

```powershell
# Vérifier que Flask est installé
pip list | findstr Flask

# Si Flask n'est pas installé
pip install flask flask-cors SPARQLWrapper spacy unidecode
```

### 3. Démarrer le serveur Flask

```powershell
python app_medical.py
```

**Résultat attendu**:
```
 * Running on http://127.0.0.1:5000
 * Running on http://localhost:5000
```

### ✅ Vérification du Backend

Ouvrir un **nouveau terminal** et tester:

```powershell
# Tester l'endpoint de santé
curl http://localhost:5000/health

# Tester la liste des médecins
curl http://localhost:5000/api/medecins

# Tester la liste des consultations
curl http://localhost:5000/api/consultations
```

**Si les médecins s'affichent**: ✅ Le backend fonctionne!

---

## 🅰️ Étape 4: Démarrer Angular

### 1. Ouvrir un nouveau terminal PowerShell

```powershell
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\WebSemantique-app
```

### 2. Installer les dépendances (première fois seulement)

```powershell
npm install
```

### 3. Démarrer le serveur Angular

```powershell
ng serve
```

**Résultat attendu**:
```
✔ Browser application bundle generation complete.
** Angular Live Development Server is listening on localhost:4200 **
```

### ✅ Vérification de l'Interface

Ouvrir le navigateur: **http://localhost:4200**

Vous devriez voir **8 boutons** dans la navigation:
1. 💊 Médicaments
2. 🩺 Symptômes
3. 👤 Patients
4. 👨‍⚕️ **Médecins** ⭐
5. 📋 **Consultations** ⭐
6. 🫀 Organes
7. ⚠️ Effets Secondaires
8. ⚙️ Admin

---

## 🧪 Étape 5: Tester le Système

### Test 1: Page Médecins

1. Cliquer sur **👨‍⚕️ Médecins**
2. Vous devriez voir **3 cartes**:
   - Dr Jean Dupont (Médecin généraliste)
   - Dr Sophie Martin (Cardiologue)
   - Dr Marc Bernard (Pneumologue)

### Test 2: Détails d'un Médecin

1. Cliquer sur une carte de médecin
2. Vous devriez voir:
   - Nom complet
   - Spécialité
   - Années d'expérience
   - Tarif
   - Horaires
   - Contact (téléphone, email)
   - Diplôme et université

### Test 3: Page Consultations

1. Cliquer sur **📋 Consultations**
2. Vous devriez voir **3 consultations**:
   - Consultation du 15 janvier (Première visite)
   - Consultation du 20 janvier (Suivi)
   - Consultation du 22 janvier (Urgence)

### Test 4: Recherche Sémantique

1. Aller sur **👤 Patients** ou **⚙️ Admin**
2. Poser une question:
   ```
   Quels sont les médecins?
   ```
3. Vous devriez voir les 3 médecins

---

## 📊 Vérification des Données

### Données Stockées dans l'Ontologie

#### ✅ Médecins (3 instances)

| Nom | Prénom | Spécialité | Expérience | Tarif |
|-----|--------|------------|------------|-------|
| Dupont | Jean | Médecin généraliste | 15 ans | 25€ |
| Martin | Sophie | Cardiologue | 20 ans | 60€ |
| Bernard | Marc | Pneumologue | 12 ans | 55€ |

#### ✅ Consultations (3 instances)

| ID | Date | Médecin | Patient | Type | Maladie |
|----|------|---------|---------|------|---------|
| Consultation001 | 15/01/2025 | DrDupont | Ali | Première visite | Grippe |
| Consultation002 | 20/01/2025 | DrMartin | Ahmed | Suivi | Hypertension |
| Consultation003 | 22/01/2025 | DrBernard | Fatma | Urgence | Asthme |

### Vérification Manuelle dans Fuseki

1. Aller sur: http://localhost:3030/myDataset/query
2. Exécuter:

```sparql
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>

# Compter les médecins
SELECT (COUNT(?medecin) as ?total) WHERE {
  ?medecin a untitled-ontology-5:Médecin .
}

# Compter les consultations
SELECT (COUNT(?consultation) as ?total) WHERE {
  ?consultation a untitled-ontology-5:Consultation .
}
```

**Résultat attendu**: 3 médecins, 3 consultations

---

## 🔧 Résolution de Problèmes

### Problème 1: "Aucun médecin trouvé" dans l'interface

**Cause**: L'ontologie n'est pas chargée dans Fuseki

**Solution**:
1. Vérifier que Fuseki est démarré
2. Recharger l'ontologie (Étape 2)
3. Redémarrer le backend Flask

### Problème 2: Erreur CORS dans le navigateur

**Cause**: Le backend n'autorise pas les requêtes depuis Angular

**Solution**:
```powershell
# Vérifier que flask-cors est installé
pip install flask-cors

# Redémarrer le backend
python app_medical.py
```

### Problème 3: "Cannot GET /api/medecins"

**Cause**: Le backend n'est pas démarré ou l'URL est incorrecte

**Solution**:
1. Vérifier que le backend est démarré: http://localhost:5000/health
2. Vérifier l'URL: http://localhost:5000/api/medecins

### Problème 4: Page blanche dans Angular

**Cause**: Erreur de compilation ou dépendances manquantes

**Solution**:
```powershell
# Supprimer node_modules et réinstaller
rm -r node_modules
npm install

# Redémarrer Angular
ng serve
```

### Problème 5: Les données ne s'affichent pas

**Étapes de diagnostic**:

1. **Vérifier Fuseki**:
   ```
   http://localhost:3030/myDataset/query
   ```
   Exécuter une requête SPARQL pour voir les médecins

2. **Vérifier le Backend**:
   ```powershell
   curl http://localhost:5000/api/medecins
   ```
   Vous devriez voir du JSON avec les médecins

3. **Vérifier la Console du Navigateur**:
   - Ouvrir F12 dans le navigateur
   - Aller dans l'onglet "Console"
   - Chercher les erreurs en rouge

4. **Vérifier la Console du Backend**:
   - Regarder le terminal où Flask est démarré
   - Chercher les erreurs ou les requêtes

---

## 📝 Commandes Rapides (Résumé)

### Terminal 1: Fuseki
```powershell
cd C:\apache-jena-fuseki-5.2.0
.\fuseki-server.bat
```

### Terminal 2: Backend Flask
```powershell
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\Projet-webSemantique
.\venv311\Scripts\Activate
python app_medical.py
```

### Terminal 3: Angular
```powershell
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\WebSemantique-app
ng serve
```

### URLs à Ouvrir
- **Fuseki**: http://localhost:3030
- **Backend**: http://localhost:5000/health
- **Angular**: http://localhost:4200
- **Médecins**: http://localhost:4200/medecins
- **Consultations**: http://localhost:4200/consultations

---

## ✅ Checklist de Démarrage

Avant de dire que le système fonctionne, vérifiez:

- [ ] Fuseki est démarré (http://localhost:3030)
- [ ] L'ontologie est chargée dans myDataset
- [ ] La requête SPARQL retourne 3 médecins
- [ ] Le backend Flask est démarré (http://localhost:5000)
- [ ] L'endpoint /api/medecins retourne du JSON
- [ ] Angular est démarré (http://localhost:4200)
- [ ] La page /medecins affiche 3 cartes
- [ ] La page /consultations affiche 3 cartes
- [ ] Pas d'erreurs dans les consoles

---

## 🎯 Questions Fréquentes

### Q: Où sont stockés les médecins?
**R**: Dans le fichier `ontology.ttl` aux lignes 1261-1328. Ils sont chargés dans Fuseki (base de données RDF).

### Q: Comment ajouter un nouveau médecin?
**R**: 
1. Modifier `ontology.ttl`
2. Ajouter une nouvelle instance (copier-coller DrDupont et modifier)
3. Recharger dans Fuseki
4. Redémarrer le backend

### Q: Les données sont-elles persistantes?
**R**: Oui, tant que vous ne supprimez pas le dataset dans Fuseki ou le fichier ontology.ttl.

### Q: Puis-je ajouter des médecins via l'interface?
**R**: Non, pour l'instant il faut modifier l'ontologie manuellement. Vous pouvez ajouter cette fonctionnalité dans l'Admin.

---

## 🆘 Support

Si vous avez des problèmes:

1. **Vérifier les logs** dans les 3 terminaux
2. **Vérifier la console** du navigateur (F12)
3. **Tester les endpoints** avec curl
4. **Vérifier Fuseki** avec une requête SPARQL manuelle

---

**Bon courage! Le système est complet et fonctionnel.** 🚀

Si les médecins ne s'affichent pas, c'est probablement que l'ontologie n'est pas chargée dans Fuseki. Suivez l'**Étape 2** attentivement!
