# 🧪 TEST SPARQL DIRECTE - Debug

## Test 1 : Vérifier que Dr_Karim existe

```sparql
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>

SELECT * WHERE {
  untitled-ontology-5:Dr_Karim ?property ?value .
}
```

**Résultat attendu** : ~18 lignes avec toutes les propriétés

---

## Test 2 : Requête spécifique pour telephoneMedecin

```sparql
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>

SELECT ?telephone WHERE {
  untitled-ontology-5:Dr_Karim untitled-ontology-5:telephoneMedecin ?telephone .
}
```

**Résultat attendu** : "+216 73 456 789"

---

## Test 3 : Requête avec OPTIONAL (comme dans le code Python)

```sparql
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>

SELECT ?telephoneMedecin WHERE {
  untitled-ontology-5:Dr_Karim a untitled-ontology-5:Médecin .
  OPTIONAL { untitled-ontology-5:Dr_Karim untitled-ontology-5:telephoneMedecin ?telephoneMedecin . }
}
```

**Résultat attendu** : "+216 73 456 789"

---

## Test 4 : Requête complète avec toutes les propriétés

```sparql
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#>

SELECT ?nomMedecin ?prenomMedecin ?specialite ?telephoneMedecin ?emailMedecin WHERE {
  untitled-ontology-5:Dr_Karim a untitled-ontology-5:Médecin .
  OPTIONAL { untitled-ontology-5:Dr_Karim untitled-ontology-5:nomMedecin ?nomMedecin . }
  OPTIONAL { untitled-ontology-5:Dr_Karim untitled-ontology-5:prenomMedecin ?prenomMedecin . }
  OPTIONAL { untitled-ontology-5:Dr_Karim untitled-ontology-5:spécialité ?specialite . }
  OPTIONAL { untitled-ontology-5:Dr_Karim untitled-ontology-5:telephoneMedecin ?telephoneMedecin . }
  OPTIONAL { untitled-ontology-5:Dr_Karim untitled-ontology-5:emailMedecin ?emailMedecin . }
}
```

**Résultat attendu** : 1 ligne avec 5 colonnes remplies

---

## Comment tester

1. Ouvrir Fuseki : http://localhost:3030
2. Cliquer sur **"query"** pour le dataset **"myDataset"**
3. Copier-coller une des requêtes ci-dessus
4. Cliquer **"Execute"**
5. Vérifier les résultats

---

## Si aucun résultat

**Cause possible** : L'ontologie n'a pas été re-uploadée dans Fuseki après les modifications.

**Solution** :
1. Supprimer le dataset "myDataset"
2. Créer un nouveau dataset "myDataset"
3. Upload le fichier : `c:\Users\yosrk\OneDrive\Bureau\WebSemantique\Projet-webSemantique\ontology.ttl`

---

## Commandes pour vérifier les logs backend

Dans le terminal Flask, chercher :
- "🔍 Entity type detected:" → doit dire "medecin"
- "📝 Entities found:" → doit dire "['Dr_Karim']"
- "🎯 Properties detected:" → doit contenir "telephoneMedecin"
- "SPARQL Query:" → copier et tester dans Fuseki

Si la requête SPARQL affichée dans les logs ne contient pas `telephoneMedecin`, c'est que `detect_properties()` ne le détecte pas.
