# 🫀 ORGANES - Guide de Test Complet

## ✅ CORRECTIONS EFFECTUÉES

### 1. **Backend NLP amélioré** (nlp_medicament_symptome.py)
- ✅ **build_organe_query()** : Ajout de blocs `OPTIONAL` pour toutes les propriétés
- ✅ **Résolution automatique des noms** :
  - `affectéPar` → Nom de la maladie (Hypertension, Asthme, COVID19)

### 2. **Propriétés supportées** (9 propriétés)
- `nomOrgane` : Nom de l'organe
- `système` : Système corporel (Cardiovasculaire, Respiratoire, etc.)
- `fonction` : Rôle de l'organe
- `localisation` : Position dans le corps
- `poidsOrgane` : Poids en grammes
- `tailleApproximative` : Dimensions
- `vascularisation` : Vaisseaux sanguins
- `innervation` : Nerfs
- `affectéPar` : Maladies qui affectent l'organe

---

## 📊 ORGANES DISPONIBLES (4 instances)

### 1. **Coeur** (ORG001)
```turtle
nomOrgane: "Cœur"
système: "Cardiovasculaire"
fonction: "Pomper le sang dans tout le corps"
localisation: "Thorax, légèrement à gauche du sternum"
tailleApproximative: "12 cm de longueur"
poidsOrgane: 300.0
vascularisation: "Artères coronaires, veines cardiaques"
innervation: "Nerf vague, nerf phrénique"
affectéPar: Hypertension
```

### 2. **Poumons** (ORG002)
```turtle
nomOrgane: "Poumons"
système: "Respiratoire"
fonction: "Échanges gazeux, oxygénation du sang"
localisation: "Thorax, de part et d'autre du cœur"
tailleApproximative: "25 cm de hauteur"
poidsOrgane: 1250.0
vascularisation: "Artères pulmonaires, veines pulmonaires"
innervation: "Nerf phrénique, plexus pulmonaire"
affectéPar: Asthme, COVID19
```

### 3. **Foie** (ORG003)
```turtle
nomOrgane: "Foie"
système: "Digestif"
fonction: "Détoxification, production de bile, métabolisme"
localisation: "Hypochondre droit, sous le diaphragme"
tailleApproximative: "15 cm de largeur"
poidsOrgane: 1500.0
vascularisation: "Artère hépatique, veine porte"
innervation: "Nerf vague, plexus hépatique"
affectéPar: (aucune maladie actuellement)
```

### 4. **Cerveau** (ORG004)
```turtle
nomOrgane: "Cerveau"
système: "Nerveux"
fonction: "Contrôle des fonctions corporelles, pensée, mémoire"
localisation: "Boîte crânienne"
tailleApproximative: "15 cm de longueur"
poidsOrgane: 1400.0
vascularisation: "Artères carotides, artères vertébrales"
innervation: "Nerfs crâniens, système nerveux central"
affectéPar: (aucune maladie actuellement)
```

---

## 🧪 QUESTIONS DE TEST (25 questions)

### 📝 **Propriétés de base** (8 questions)

1. **Quel est le nom du coeur ?**
   - Attendu : `Cœur`
   - Propriété : `nomOrgane`

2. **Quel est le système du coeur ?**
   - Attendu : `Cardiovasculaire`
   - Propriété : `système`

3. **Quelle est la fonction du foie ?**
   - Attendu : `Détoxification, production de bile, métabolisme`
   - Propriété : `fonction`

4. **Où se situe le cerveau ?**
   - Attendu : `Boîte crânienne`
   - Propriété : `localisation`

5. **Où sont localisés les poumons ?**
   - Attendu : `Thorax, de part et d'autre du cœur`
   - Propriété : `localisation`

6. **Quelle est la taille du coeur ?**
   - Attendu : `12 cm de longueur`
   - Propriété : `tailleApproximative`

7. **Quelle est la taille approximative du cerveau ?**
   - Attendu : `15 cm de longueur`
   - Propriété : `tailleApproximative`

8. **Quel système appartient le foie ?**
   - Attendu : `Digestif`
   - Propriété : `système`

---

### ⚖️ **Propriétés numériques** (4 questions)

9. **Quel est le poids du coeur ?**
   - Attendu : `300.0` (grammes)
   - Propriété : `poidsOrgane`

10. **Combien pèse le foie ?**
    - Attendu : `1500.0` (grammes)
    - Propriété : `poidsOrgane`

11. **Quelle est la masse du cerveau ?**
    - Attendu : `1400.0` (grammes)
    - Propriété : `poidsOrgane`

12. **Quel est le poids des poumons ?**
    - Attendu : `1250.0` (grammes)
    - Propriété : `poidsOrgane`

---

### 🔬 **Propriétés anatomiques** (5 questions)

13. **Quelle est la vascularisation du coeur ?**
    - Attendu : `Artères coronaires, veines cardiaques`
    - Propriété : `vascularisation`

14. **Quels vaisseaux irriguent le foie ?**
    - Attendu : `Artère hépatique, veine porte`
    - Propriété : `vascularisation`

15. **Quelle est l'innervation du cerveau ?**
    - Attendu : `Nerfs crâniens, système nerveux central`
    - Propriété : `innervation`

16. **Quels nerfs innervent les poumons ?**
    - Attendu : `Nerf phrénique, plexus pulmonaire`
    - Propriété : `innervation`

17. **Quelle est la vascularisation du cerveau ?**
    - Attendu : `Artères carotides, artères vertébrales`
    - Propriété : `vascularisation`

---

### 🦠 **Relations avec maladies** (8 questions)

18. **Quelle maladie affecte le coeur ?**
    - Attendu : `Hypertension`
    - Propriété : `affectéPar`

19. **Quelles maladies touchent les poumons ?**
    - Attendu : `Asthme`, `COVID19` (2 résultats)
    - Propriété : `affectéPar`

20. **Le foie est-il affecté par une maladie ?**
    - Attendu : (aucun résultat ou vide)
    - Propriété : `affectéPar`

21. **Par quelle maladie est affecté le coeur ?**
    - Attendu : `Hypertension`
    - Propriété : `affectéPar`

22. **Quel organe est touché par l'asthme ?**
    - Attendu : `Poumons`
    - Note : Requête inverse

23. **Quel organe est affecté par l'hypertension ?**
    - Attendu : `Coeur`
    - Note : Requête inverse

24. **Quel organe est touché par le COVID19 ?**
    - Attendu : `Poumons`
    - Note : Requête inverse

25. **Quels organes sont affectés par des maladies ?**
    - Attendu : `Coeur`, `Poumons` (2 organes)
    - Note : Requête de liste

---

## 🚀 PROCÉDURE DE TEST

### Étape 1 : **S'assurer que l'ontologie est à jour dans Fuseki**
Si vous avez déjà re-uploadé l'ontologie pour les consultations, les organes sont déjà à jour.

### Étape 2 : **Redémarrer Flask**
```powershell
cd Projet-webSemantique
.\venv311\Scripts\Activate.ps1
python app_medical.py
```

### Étape 3 : **Tester dans l'interface Angular**
- URL : http://localhost:4200/organes
- Ou utiliser la page générique de recherche

---

## 🎯 VARIATIONS DE FORMULATION

### Synonymes supportés
- **nom** : "nom", "appelé", "s'appelle", "nommé"
- **système** : "système", "appareil", "systeme"
- **fonction** : "fonction", "rôle", "role", "utilité"
- **localisation** : "localisation", "situé", "situe", "où", "position"
- **poids** : "poids", "masse"
- **taille** : "taille", "dimension", "grandeur"
- **affecté par** : "affecté par", "touché par", "malade"

### Exemples de variations
- "Quel est le rôle du foie ?" → fonction
- "Où est situé le cerveau ?" → localisation
- "Quelle est la masse du coeur ?" → poids
- "Quel organe est malade d'hypertension ?" → affectéPar (inverse)

---

## 📋 CHECKLIST FINALE

- [ ] Ontology.ttl à jour dans Fuseki
- [ ] Flask redémarré (port 5000)
- [ ] Angular lancé (port 4200)
- [ ] 25 questions testées
- [ ] Object properties résolus (noms de maladies)
- [ ] OPTIONAL blocks fonctionnels
- [ ] Noms d'organes reconnus (Coeur, Poumons, Foie, Cerveau)

---

## 💡 AMÉLIORATIONS POSSIBLES

### Ajouter plus d'organes
- Rein, Estomac, Intestin, Pancréas, Rate, Vessie

### Ajouter plus de propriétés
- Couleur, texture, régénération possible, maladies courantes

### Lier aux traitements
- Créer propriété `traitéPar` pour lier organes → médicaments

**Prêt pour des questions intelligentes sur les organes ! 🫀**
