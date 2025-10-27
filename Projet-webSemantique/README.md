# Projet-webSemantique — Backend

This README explains how to run the backend and the Fuseki triple store used by the project.

## Prerequisites
- Python 3.8+ (with a virtual environment recommended)
- Java 17+ (required by recent Fuseki releases)
- Apache Jena Fuseki (server)
- Node/npm only needed for the frontend (in `WebSemantique-app`)

## Quick overview
- `app.py` — Flask backend that exposes:
  - `/ask` — NLP -> SPARQL question endpoint
  - CRUD for `Maladie` and `Traitement` (e.g. `/maladie`, `/traitement`)
  - (no AI endpoints included)
  - `/health` — health endpoint (checks Fuseki connectivity)
- `ontology.ttl` — OWL/Turtle ontology used as sample data

## Install Python deps
From the `Projet-webSemantique` folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install flask SPARQLWrapper spacy unidecode flask-cors requests
python -m spacy download fr_core_news_md
```

## Install Java (if needed)
Fuseki requires Java 17+ for recent releases. Confirm your version:

```powershell
java -version
```

If the version is older than 17, install Temurin JDK 17 via winget (recommended):

```powershell
winget install --exact --id Eclipse.Temurin.17
```

Alternatively, download MSI from https://adoptium.net/ and install.

After installing, reopen PowerShell and confirm `java -version` shows 17 or higher.

## Download & run Fuseki (example)
1. Download Fuseki from https://jena.apache.org/download/ and extract.
2. Run Fuseki from the extracted directory (enable updates):

```powershell
cd C:\path\to\apache-jena-fuseki-<version>
.\fuseki-server.bat --update
```

3. Open the admin UI at http://localhost:3030/ and create a dataset named `myDataset`.
   - When creating, enable updates (so `/myDataset/update` is available).
   - Use the UI to upload `ontology.ttl` (found in this repo) under your dataset.

## Run the backend
With the virtualenv activated:

```powershell
python app.py
```

By default Flask runs on http://127.0.0.1:5000.

## Notes
This backend does not call any external AI services. All functionality is local and deterministic.

## Useful endpoints (examples)
- Health (checks Fuseki):
  - GET http://127.0.0.1:5000/health
- Create a maladie:
  - POST http://127.0.0.1:5000/maladie
  - Body JSON: { "name": "TestDisease", "gravitéMaladie": "moyenne" }
- Create a traitement:
  - POST http://127.0.0.1:5000/traitement
  - Body JSON: { "name": "T1", "aNomT":"Paracétamol", "dosage":"2", "duréeTraitement":10, "traite":"TestDisease" }
- Ask question (NLP -> SPARQL):
  - POST http://127.0.0.1:5000/ask
  - Body JSON: { "question": "Quel est l'email de Ali ?" }

## Testing Fuseki directly (PowerShell)
Count triples:

```powershell
Invoke-RestMethod -Uri 'http://localhost:3030/myDataset/sparql' -Method Post -Body @{ query = 'SELECT (COUNT(*) AS ?c) WHERE { ?s ?p ?o }' } -ContentType 'application/x-www-form-urlencoded'
```

Query triples for a subject (replace `TestDisease`):

```powershell
$q = 'PREFIX untitled-ontology-5: <http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#> SELECT ?p ?o WHERE { untitled-ontology-5:TestDisease ?p ?o }'
Invoke-RestMethod -Uri 'http://localhost:3030/myDataset/sparql' -Method Post -Body @{ query = $q } -ContentType 'application/x-www-form-urlencoded'
```

## Next recommended steps
- Wire the Angular frontend (`WebSemantique-app`) to the backend endpoints.
- Add unit and integration tests (pytest / Flask test client).
- Harden update logic (partial updates instead of delete-all/insert).

If you want, I can add the frontend wiring next (list/create/update/delete views for `Maladie` and `Traitement`) or add a small test suite. Open an issue or tell me which next step you prefer.
