# 🎨 Guide Interface Angular - Organes et Effets Secondaires

## 🚀 Démarrage de l'Interface

### 1. Démarrer le serveur Angular
```powershell
cd C:\Users\yosrk\OneDrive\Bureau\WebSemantique\WebSemantique-app
ng serve
```

### 2. Ouvrir dans le navigateur
**URL:** http://localhost:4200

---

## 📍 Navigation

L'interface contient maintenant **6 sections** dans la barre de navigation:

1. **💊 Médicaments** - Liste et recherche de médicaments
2. **🩺 Symptômes** - Liste et recherche de symptômes
3. **👤 Patients** - Recherche de patients
4. **🫀 Organes** ⭐ NOUVEAU - Liste et détails des organes
5. **⚠️ Effets Secondaires** ⭐ NOUVEAU - Liste et détails des effets secondaires
6. **⚙️ Admin** - Administration

---

## 🫀 Section Organes

### Fonctionnalités

#### 1. **Vue Liste**
- Affiche tous les organes disponibles (4 organes)
- Cartes colorées par système:
  - 🔴 **Cardiovasculaire** (Cœur)
  - 🔵 **Respiratoire** (Poumons)
  - 🟠 **Digestif** (Foie)
  - 🟣 **Nerveux** (Cerveau)

#### 2. **Barre de Recherche**
- Recherche par:
  - Nom de l'organe
  - Système
  - Fonction

#### 3. **Informations Affichées (Liste)**
- Nom de l'organe
- Système organique (badge coloré)
- Fonction principale
- Poids (en grammes)
- Maladie associée (si applicable)

#### 4. **Vue Détails** (clic sur une carte)
- **Fonction** complète
- **Localisation** anatomique
- **Taille** approximative
- **Poids** exact
- **Vascularisation** (artères/veines)
- **Innervation** (nerfs)
- **Maladies** affectant l'organe

### Exemple d'Utilisation

1. Cliquer sur **🫀 Organes** dans la navigation
2. Voir la liste des 4 organes
3. Utiliser la barre de recherche: "cœur"
4. Cliquer sur la carte "Cœur"
5. Voir tous les détails anatomiques
6. Cliquer "← Retour à la liste" pour revenir

---

## ⚠️ Section Effets Secondaires

### Fonctionnalités

#### 1. **Vue Liste**
- Affiche tous les effets secondaires (3 effets)
- Cartes avec badges de gravité:
  - 🟢 **Mineure** (Somnolence)
  - 🟡 **Modérée** (Nausées)
  - 🔴 **Sévère** (Hypoglycémie)

#### 2. **Barre de Recherche**
- Recherche par:
  - Nom de l'effet
  - Description
  - Gravité
  - Médicament causant l'effet

#### 3. **Informations Affichées (Liste)**
- Nom de l'effet
- Gravité (badge coloré)
- Description
- Fréquence d'apparition
- Réversibilité (✅/⚠️)
- Médicament causant l'effet
- Patient affecté

#### 4. **Vue Détails** (clic sur une carte)
- **Description** complète
- **Gravité** avec code couleur
- **Fréquence** d'apparition
- **Délai d'apparition** (heures/jours)
- **Durée typique** (jours)
- **Réversibilité** (oui/non)
- **Arrêt du traitement** nécessaire (oui/non)
- **Médicament** causant l'effet
- **Patient** affecté
- **Symptômes associés**
- **Complications** possibles

### Exemple d'Utilisation

1. Cliquer sur **⚠️ Effets Secondaires** dans la navigation
2. Voir la liste des 3 effets
3. Utiliser la barre de recherche: "Paracétamol"
4. Cliquer sur la carte "Somnolence"
5. Voir tous les détails de l'effet
6. Cliquer "← Retour à la liste" pour revenir

---

## 🎨 Design et UX

### Codes Couleurs

#### Systèmes Organiques
- 🔴 **Cardiovasculaire** - Rouge clair
- 🔵 **Respiratoire** - Bleu clair
- 🟠 **Digestif** - Orange clair
- 🟣 **Nerveux** - Violet clair

#### Gravité des Effets
- 🟢 **Mineure** - Vert (pas de danger)
- 🟡 **Modérée** - Jaune (surveillance)
- 🔴 **Sévère** - Rouge (intervention)
- ⚫ **Critique** - Gris foncé (urgence)

### Interactions
- **Hover** sur les cartes: Élévation et ombre
- **Clic** sur une carte: Affiche les détails
- **Bouton retour**: Retour à la liste
- **Recherche en temps réel**: Filtrage instantané

---

## 📊 Données Affichées

### Organes (4 instances)

| Organe | Système | Poids | Maladie |
|--------|---------|-------|---------|
| Cœur | Cardiovasculaire | 300g | Hypertension |
| Poumons | Respiratoire | 1250g | Asthme, COVID-19 |
| Foie | Digestif | 1500g | - |
| Cerveau | Nerveux | 1400g | - |

### Effets Secondaires (3 instances)

| Effet | Gravité | Médicament | Patient |
|-------|---------|------------|---------|
| Somnolence | Mineure | Paracétamol | Ali |
| Nausées Médicamenteuses | Modérée | Amoxicilline | Fatma |
| Hypoglycémie | Sévère | Insuline | Ahmed |

---

## 🔧 Dépannage

### L'interface ne charge pas les données

**Vérifier:**
1. Le backend Flask est démarré: `python app_medical.py`
2. Fuseki est démarré avec les données
3. Pas d'erreurs dans la console du navigateur (F12)

### Les nouveaux boutons n'apparaissent pas

**Solution:**
1. Arrêter Angular (Ctrl+C)
2. Redémarrer: `ng serve`
3. Vider le cache du navigateur (Ctrl+Shift+R)

### Erreur 404 sur les endpoints

**Vérifier:**
- Backend accessible: http://localhost:5000/health
- Endpoints disponibles:
  - http://localhost:5000/api/organes
  - http://localhost:5000/api/effets-secondaires

---

## 🎯 Fonctionnalités Clés

### ✅ Implémenté
- Navigation complète avec 6 sections
- Cartes interactives avec hover
- Vue liste et vue détails
- Recherche en temps réel
- Badges colorés par gravité/système
- Design responsive
- Animations fluides

### 🔮 Améliorations Futures Possibles
- Export PDF des détails
- Comparaison d'organes côte à côte
- Graphiques de gravité des effets
- Filtres avancés (par système, par gravité)
- Mode sombre
- Favoris

---

## 📱 Responsive Design

L'interface s'adapte automatiquement:
- **Desktop**: Grille 3 colonnes
- **Tablette**: Grille 2 colonnes
- **Mobile**: 1 colonne

---

## 🚀 Commandes Rapides

```powershell
# Démarrer l'interface
cd WebSemantique-app
ng serve

# Ouvrir dans le navigateur
start http://localhost:4200

# Accès direct aux sections
start http://localhost:4200/organes
start http://localhost:4200/effets-secondaires
```

---

## 📚 Fichiers Créés

### Composants Angular
- `organe-search/organe-search.component.ts` - Logique
- `organe-search/organe-search.component.html` - Template
- `organe-search/organe-search.component.css` - Styles
- `effet-secondaire-search/effet-secondaire-search.component.ts` - Logique
- `effet-secondaire-search/effet-secondaire-search.component.html` - Template
- `effet-secondaire-search/effet-secondaire-search.component.css` - Styles

### Configuration
- `app.html` - Navigation mise à jour
- `app.routes.ts` - Routes ajoutées

---

**Interface complète et prête à l'emploi!** 🎉

Profitez de votre nouveau système de recherche sémantique médical avec organes et effets secondaires! 🏥
