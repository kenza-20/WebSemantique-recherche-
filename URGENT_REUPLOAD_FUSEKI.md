# ⚠️ ÉTAPE CRITIQUE MANQUANTE

## 🚨 PROBLÈME IDENTIFIÉ

Vous avez modifié `ontology.ttl` pour ajouter **17 propriétés** aux médecins, MAIS vous n'avez **PAS re-uploadé** l'ontologie dans Fuseki !

Fuseki utilise encore l'**ancienne version** avec seulement 3 propriétés par médecin.

---

## ✅ SOLUTION : RE-UPLOAD DE L'ONTOLOGIE

### Étape 1 : Ouvrir Fuseki
http://localhost:3030

### Étape 2 : Supprimer l'ancien dataset
1. Cliquer sur **"manage datasets"**
2. Trouver **"myDataset"**
3. Cliquer sur le bouton **"delete"** (poubelle rouge)
4. Confirmer la suppression

### Étape 3 : Créer un nouveau dataset
1. Cliquer sur **"add new dataset"**
2. **Dataset name** : `myDataset`
3. **Dataset type** : **Persistent (TDB2)**
4. Cliquer **"create dataset"**

### Étape 4 : Upload l'ontologie MISE À JOUR
1. Cliquer sur le dataset **"myDataset"**
2. Aller dans l'onglet **"upload data"**
3. Cliquer **"select files"**
4. Choisir : `c:\Users\yosrk\OneDrive\Bureau\WebSemantique\Projet-webSemantique\ontology.ttl`
5. Cliquer **"upload now"**
6. Attendre le message **"Upload successful"**

### Étape 5 : Vérifier
1. Aller dans l'onglet **"query"**
2. Copier-coller cette requête :

```sparql
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>

SELECT * WHERE {
  untitled-ontology-5:Dr_Karim ?property ?value .
}
```

3. Cliquer **"Execute"**
4. **Résultat attendu** : ~18 lignes avec toutes les propriétés :
   - nomMedecin: "Karim"
   - prenomMedecin: "Sami"  
   - spécialité: "Médecin généraliste"
   - telephoneMedecin: "+216 73 456 789"
   - emailMedecin: "s.karim@cabinet.tn"
   - etc.

---

## 🎯 APRÈS LE RE-UPLOAD

**Sans redémarrer Flask**, retester dans l'interface Angular :
- "Quel est le téléphone de Dr_Karim ?" → Devrait afficher **"+216 73 456 789"** ✅

---

## ⏱️ TEMPS ESTIMÉ

**2 minutes** pour supprimer, recréer et uploader.

---

## 🔍 COMMENT VÉRIFIER QUE C'EST FAIT

Dans Fuseki Query, exécuter :
```sparql
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>

SELECT (COUNT(?prop) as ?count) WHERE {
  untitled-ontology-5:Dr_Karim ?prop ?value .
}
```

**Résultat attendu** : `count = 18` ou plus (au lieu de 3-5)

---

**C'EST L'ÉTAPE LA PLUS IMPORTANTE ! Sans elle, rien ne fonctionnera ! 🚨**
