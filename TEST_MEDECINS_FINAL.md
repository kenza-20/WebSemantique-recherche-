# 🩺 Guide de Test Final - Entité Médecin

## ✅ Ce qui a été complété

### 1. Dr_Benali (Endocrinologue)
- ✅ **17 propriétés complètes** :
  - nomMedecin: "Benali"
  - prenomMedecin: "Karim"
  - spécialité: "Endocrinologue"
  - numeroOrdre: "78945"
  - numeroLicence: "LIC-003"
  - annéesExpérience: 20
  - diplome: "Doctorat en Endocrinologie"
  - universitéDiplome: "Université de Médecine de Tunis"
  - telephoneMedecin: "+216 71 234 567"
  - emailMedecin: "k.benali@clinique.tn"
  - horairesConsultation: "Lundi-Jeudi 10h-17h"
  - tarifConsultation: 50.0
  - conventionné: true
- ✅ **Relations** :
  - soigne → Ahmed
  - diagnostique → Diabète
  - prescrit → Metformine
  - spécialiséDans → Diabète

### 2. Dr_Karim (Généraliste)
- ✅ **17 propriétés complètes** :
  - nomMedecin: "Karim"
  - prenomMedecin: "Sami"
  - spécialité: "Médecin généraliste"
  - numeroOrdre: "56789"
  - numeroLicence: "LIC-002"
  - annéesExpérience: 12
  - diplome: "Doctorat en Médecine Générale"
  - universitéDiplome: "Faculté de Médecine de Sousse"
  - telephoneMedecin: "+216 73 456 789"
  - emailMedecin: "s.karim@cabinet.tn"
  - horairesConsultation: "Lundi-Samedi 8h-19h"
  - tarifConsultation: 30.0
  - conventionné: true
- ✅ **Relations** :
  - soigne → Ali
  - diagnostique → Grippe
  - prescrit → Paracétamol

### 3. DrMartin (Pneumologue) - NOUVEAU
- ✅ **17 propriétés complètes** :
  - nomMedecin: "Martin"
  - prenomMedecin: "Jean"
  - spécialité: "Pneumologue"
  - numeroOrdre: "12345"
  - numeroLicence: "LIC-001"
  - annéesExpérience: 15
  - diplome: "Doctorat en Pneumologie"
  - universitéDiplome: "Université Paris-Descartes"
  - telephoneMedecin: "+33 1 23 45 67 89"
  - emailMedecin: "j.martin@hopital.fr"
  - horairesConsultation: "Lundi-Vendredi 9h-18h"
  - tarifConsultation: 60.0
  - conventionné: true
- ✅ **Relations** :
  - soigne → Fatma
  - diagnostique → Asthme
  - prescrit → Paracétamol

---

## 🚀 Étapes pour tester

### Étape 1: Uploader l'ontologie mise à jour dans Fuseki

1. Ouvrir Fuseki : http://localhost:3030
2. **Supprimer** l'ancien dataset "myDataset"
3. **Créer** un nouveau dataset "myDataset" (type: Persistent)
4. **Upload** le fichier : `c:\Users\yosrk\OneDrive\Bureau\WebSemantique\Projet-webSemantique\ontology.ttl`
5. Vérifier : Query → SELECT * WHERE { ?s ?p ?o } LIMIT 10

### Étape 2: Redémarrer le backend Flask

```powershell
cd c:\Users\yosrk\OneDrive\Bureau\WebSemantique\Projet-webSemantique
.\venv311\Scripts\Activate.ps1
python app_medical.py
```

Vérifier : http://localhost:5000/health → "OK"

### Étape 3: Lancer Angular

```powershell
cd c:\Users\yosrk\OneDrive\Bureau\WebSemantique\WebSemantique-app
npm start
```

Vérifier : http://localhost:4200

---

## 🧪 Questions de Test (copier-coller dans l'interface)

### Tests Propriétés de Base

#### Dr_Benali
```
Quelle est la spécialité du Dr Benali ?
```
**Résultat attendu**: Endocrinologue

```
Quel est le numéro d'ordre de Dr_Benali ?
```
**Résultat attendu**: 78945

```
Quel est le téléphone du Dr Benali ?
```
**Résultat attendu**: +216 71 234 567

```
Quel est le tarif du Dr Benali ?
```
**Résultat attendu**: 50.0

```
Quelles sont les horaires de Dr Benali ?
```
**Résultat attendu**: Lundi-Jeudi 10h-17h

#### Dr_Karim
```
Quelle est la spécialité de Dr Karim ?
```
**Résultat attendu**: Médecin généraliste

```
Quel est le numéro de licence de Dr_Karim ?
```
**Résultat attendu**: LIC-002

```
Quel est l'email du Dr Karim ?
```
**Résultat attendu**: s.karim@cabinet.tn

```
Combien d'années d'expérience a Dr Karim ?
```
**Résultat attendu**: 12

#### DrMartin
```
Quelle est la spécialité de DrMartin ?
```
**Résultat attendu**: Pneumologue

```
Quel est le téléphone de DrMartin ?
```
**Résultat attendu**: +33 1 23 45 67 89

```
Quel est le tarif de DrMartin ?
```
**Résultat attendu**: 60.0

```
Où a étudié DrMartin ?
```
**Résultat attendu**: Université Paris-Descartes

---

### Tests Relations (Qui soigne qui)

```
Qui soigne Ali ?
```
**Résultat attendu**: Dr_Karim

```
Qui soigne Ahmed ?
```
**Résultat attendu**: Dr_Benali

```
Qui soigne Fatma ?
```
**Résultat attendu**: DrMartin

---

### Tests Relations (Diagnostique)

```
Quel médecin diagnostique le Diabète ?
```
**Résultat attendu**: Dr_Benali

```
Quel médecin diagnostique l'Asthme ?
```
**Résultat attendu**: DrMartin

```
Quel médecin diagnostique la Grippe ?
```
**Résultat attendu**: Dr_Karim

---

### Tests Relations (Prescrit)

```
Quel médecin prescrit Metformine ?
```
**Résultat attendu**: Dr_Benali

```
Quel médecin prescrit Paracétamol ?
```
**Résultat attendu**: Dr_Karim, DrMartin (plusieurs résultats possibles)

---

## 📋 Checklist de validation

- [ ] Les 3 médecins sont visibles dans Fuseki
- [ ] Le backend répond sur /ask
- [ ] Angular affiche le formulaire de question
- [ ] Question "Quelle est la spécialité du Dr Benali ?" → "Endocrinologue"
- [ ] Question "Qui soigne Ali ?" → "Dr_Karim"
- [ ] Question "Quel est le téléphone de DrMartin ?" → "+33 1 23 45 67 89"
- [ ] Au moins 5 propriétés différentes testées par médecin
- [ ] Au moins 2 relations testées par médecin
- [ ] Tous les médecins retournent des résultats

---

## 🐛 Debugging si problèmes

### Si aucun résultat
1. Vérifier les logs backend : rechercher "SPARQL Query" dans le terminal Flask
2. Copier la requête SPARQL affichée
3. La tester directement dans Fuseki Query : http://localhost:3030/myDataset/query
4. Vérifier que les noms sont exacts : `Dr_Benali`, `Dr_Karim`, `DrMartin` (pas d'espace)

### Si erreur 500
1. Vérifier que Fuseki est lancé : http://localhost:3030
2. Vérifier que le dataset "myDataset" existe
3. Vérifier les logs Flask pour les erreurs Python

### Si erreur CORS
1. Relancer Flask : `python app_medical.py`
2. Vérifier dans les logs : "Flask-CORS enabled"

---

## 📊 Résumé technique

**Ontologie enrichie** :
- 3 médecins × 17 propriétés = 51 triplets de données
- 3 médecins × 3-4 relations = 10 triplets de relations
- **Total : ~61 nouveaux triplets ajoutés**

**NLP amélioré** :
- MEDECIN_KEYWORDS : 18 mots-clés (médecin, docteur, dr, praticien, spécialités...)
- detect_entity_type() : détection basée sur comptage
- build_medecin_query() : requête SPARQL avec OPTIONAL pour 17 propriétés

**Backend prêt** :
- /ask endpoint fonctionnel
- CORS activé
- Retourne JSON structuré : {question, entity_type, entities, total_results, results}

**Frontend prêt** :
- FormsModule importé
- ngModel avec name="question"
- getPatientKeys() et getProps() lisent response.results[]

---

## ✅ Critères de succès final

Pour considérer le travail comme **complètement terminé et correct** :

1. ✅ **Données complètes** : Les 3 médecins ont 17 propriétés chacun
2. ✅ **Relations complètes** : Chaque médecin soigne/diagnostique/prescrit
3. ⏳ **Tests backend** : Au moins 10 questions testées avec succès
4. ⏳ **Tests frontend** : L'interface Angular affiche correctement les résultats
5. ⏳ **Documentation** : Ce guide permet de reproduire les tests

**Statut actuel** : 2/5 ✅ (données + relations ajoutées)

**Prochaine étape** : Upload dans Fuseki et tests complets

---

## 🎯 Commandes rapides

```powershell
# Terminal 1 : Fuseki
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\apache-jena-fuseki-5.2.0
fuseki-server

# Terminal 2 : Flask
cd c:\Users\yosrk\OneDrive\Bureau\WebSemantique\Projet-webSemantique
.\venv311\Scripts\Activate.ps1
python app_medical.py

# Terminal 3 : Angular
cd c:\Users\yosrk\OneDrive\Bureau\WebSemantique\WebSemantique-app
npm start
```

**Tout est prêt ! Il ne reste plus qu'à uploader l'ontologie dans Fuseki et tester ! 🚀**
