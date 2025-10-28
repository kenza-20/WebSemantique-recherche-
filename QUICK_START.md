# 🚀 Guide de Démarrage Rapide

## Installation en 5 Minutes

### 1️⃣ Backend Python (2 min)

```powershell
# Ouvrir PowerShell dans le dossier Projet-webSemantique
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\Projet-webSemantique

# Créer et activer l'environnement virtuel
python -m venv venv
.\venv\Scripts\Activate

# Installer les dépendances
pip install -r requirements.txt

# Télécharger le modèle SpaCy français
python -m spacy download fr_core_news_md
```

### 2️⃣ Fuseki (1 min)

1. Télécharger Fuseki: https://jena.apache.org/download/
2. Extraire et lancer: `.\fuseki-server.bat`
3. Ouvrir http://localhost:3030
4. Créer un dataset "myDataset"
5. Charger `ontology.ttl`

### 3️⃣ Frontend Angular (2 min)

```powershell
# Ouvrir un nouveau PowerShell dans WebSemantique-app
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\WebSemantique-app

# Installer les dépendances (première fois seulement)
npm install
```

---

## Lancement

### Terminal 1: Fuseki
```powershell
cd apache-jena-fuseki-x.x.x
.\fuseki-server.bat
```

### Terminal 2: Backend Flask
```powershell
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\Projet-webSemantique
.\venv\Scripts\Activate
python app_medical.py
```

### Terminal 3: Frontend Angular
```powershell
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\WebSemantique-app
ng serve
```

---

## Accès

- **Frontend**: http://localhost:4200
- **Backend API**: http://localhost:5000
- **Fuseki**: http://localhost:3030

---

## Test Rapide

1. Ouvrir http://localhost:4200
2. Cliquer sur "Médicaments"
3. Essayer: "Quel est le dosage du Paracétamol?"
4. Voir les résultats! ✨

---

## Commandes Utiles

```powershell
# Tester l'API Backend
curl http://localhost:5000/health

# Tester une recherche
curl -X POST http://localhost:5000/api/search -H "Content-Type: application/json" -d "{\"question\": \"Liste tous les médicaments\"}"

# Lister les médicaments
curl http://localhost:5000/api/medicaments

# Lister les symptômes
curl http://localhost:5000/api/symptomes
```

---

## Dépannage Express

| Problème | Solution |
|----------|----------|
| Port 5000 occupé | Changer le port dans `app_medical.py` |
| Erreur SpaCy | `python -m spacy download fr_core_news_md` |
| Fuseki ne démarre pas | Vérifier Java: `java -version` |
| CORS error | Vérifier que Flask CORS est activé |

---

**C'est tout! Vous êtes prêt! 🎉**
