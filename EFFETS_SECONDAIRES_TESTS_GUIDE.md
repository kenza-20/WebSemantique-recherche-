# ⚠️ EFFETS SECONDAIRES - Guide de Test Complet

## ✅ CORRECTIONS EFFECTUÉES

### 1. **Backend NLP amélioré** (nlp_medicament_symptome.py)
- ✅ **build_effet_secondaire_query()** : Ajout de blocs `OPTIONAL` pour toutes les propriétés
- ✅ **Résolution automatique des noms** :
  - `causéPar` → Nom du médicament (Paracétamol, Amoxicilline, Insuline)
  - `affectePatient` → Nom du patient (Ali, Fatma, Ahmed)
  - `peutConduireA` → Nom de la maladie (Diabète)

### 2. **Propriétés supportées** (11 propriétés)
- `nomEffet` : Nom de l'effet secondaire
- `description` : Description détaillée
- `gravitéEffet` : Niveau de gravité (Mineure, Modérée, Sévère)
- `fréquence` : Fréquence d'apparition (Fréquent, Occasionnel, Rare)
- `délaiApparition` : Délai avant apparition (heures)
- `duréeTypique` : Durée typique (heures)
- `réversible` : Est-ce réversible ? (boolean)
- `nécessiteArrêtTraitement` : Faut-il arrêter le traitement ? (boolean)
- `causéPar` : Médicament qui cause l'effet
- `affectePatient` : Patient affecté
- `peutConduireA` : Maladie potentielle résultante

---

## 📊 EFFETS SECONDAIRES DISPONIBLES (3 instances)

### 1. **Somnolence** (ES001)
```turtle
nomEffet: "Somnolence"
description: "Fatigue excessive et envie de dormir"
gravitéEffet: "Mineure"
fréquence: "Fréquent"
délaiApparition: 2 (heures)
duréeTypique: 4 (heures)
réversible: true
nécessiteArrêtTraitement: false
symptomesAssociés: "Fatigue, baisse de concentration"
causéPar: Paracétamol
affectePatient: Ali
```

### 2. **NauséesMédicament** (ES002)
```turtle
nomEffet: "Nausées médicamenteuses"
description: "Sensation de nausée après prise du médicament"
gravitéEffet: "Modérée"
fréquence: "Occasionnel"
délaiApparition: 1 (heure)
duréeTypique: 2 (heures)
réversible: true
nécessiteArrêtTraitement: false
symptomesAssociés: "Vomissements, perte d'appétit"
causéPar: Amoxicilline
affectePatient: Fatma
```

### 3. **Hypoglycémie** (ES003)
```turtle
nomEffet: "Hypoglycémie"
description: "Baisse dangereuse du taux de sucre dans le sang"
gravitéEffet: "Sévère"
fréquence: "Rare"
délaiApparition: 4 (heures)
duréeTypique: 24 (heures)
réversible: true
nécessiteArrêtTraitement: true
symptomesAssociés: "Vertiges, sueurs froides, perte de connaissance"
causéPar: Insuline
affectePatient: Ahmed
peutConduireA: Diabète
```

---

## 🧪 QUESTIONS DE TEST (30 questions)

### 📝 **Propriétés de base** (9 questions)

1. **Quel est le nom de la somnolence ?**
   - Attendu : `Somnolence`
   - Propriété : `nomEffet`

2. **Quelle est la description de l'hypoglycémie ?**
   - Attendu : `Baisse dangereuse du taux de sucre dans le sang`
   - Propriété : `description`

3. **Quelle est la description des nausées médicamenteuses ?**
   - Attendu : `Sensation de nausée après prise du médicament`
   - Propriété : `description`

4. **C'est quoi la somnolence ?**
   - Attendu : `Fatigue excessive et envie de dormir`
   - Propriété : `description`

5. **Quelle est la gravité de la somnolence ?**
   - Attendu : `Mineure`
   - Propriété : `gravitéEffet`

6. **Quelle est la gravité de l'hypoglycémie ?**
   - Attendu : `Sévère`
   - Propriété : `gravitéEffet`

7. **Quelle est la fréquence de la somnolence ?**
   - Attendu : `Fréquent`
   - Propriété : `fréquence`

8. **Quelle est la fréquence de l'hypoglycémie ?**
   - Attendu : `Rare`
   - Propriété : `fréquence`

9. **Est-ce que les nausées médicamenteuses sont fréquentes ?**
   - Attendu : `Occasionnel`
   - Propriété : `fréquence`

---

### ⏱️ **Propriétés temporelles** (6 questions)

10. **Quel est le délai d'apparition de la somnolence ?**
    - Attendu : `2` (heures)
    - Propriété : `délaiApparition`

11. **Combien de temps avant l'hypoglycémie ?**
    - Attendu : `4` (heures)
    - Propriété : `délaiApparition`

12. **Quand apparaissent les nausées médicamenteuses ?**
    - Attendu : `1` (heure)
    - Propriété : `délaiApparition`

13. **Quelle est la durée de la somnolence ?**
    - Attendu : `4` (heures)
    - Propriété : `duréeTypique`

14. **Combien de temps dure l'hypoglycémie ?**
    - Attendu : `24` (heures)
    - Propriété : `duréeTypique`

15. **Pendant combien de temps les nausées ?**
    - Attendu : `2` (heures)
    - Propriété : `duréeTypique`

---

### ✅ **Propriétés booléennes** (6 questions)

16. **La somnolence est-elle réversible ?**
    - Attendu : `true`
    - Propriété : `réversible`

17. **L'hypoglycémie est-elle réversible ?**
    - Attendu : `true`
    - Propriété : `réversible`

18. **La somnolence nécessite-t-elle l'arrêt du traitement ?**
    - Attendu : `false`
    - Propriété : `nécessiteArrêtTraitement`

19. **L'hypoglycémie nécessite-t-elle l'arrêt du traitement ?**
    - Attendu : `true`
    - Propriété : `nécessiteArrêtTraitement`

20. **Faut-il arrêter le traitement en cas de nausées médicamenteuses ?**
    - Attendu : `false`
    - Propriété : `nécessiteArrêtTraitement`

21. **Les nausées médicamenteuses sont-elles permanentes ?**
    - Attendu : `true` (réversible = non permanent)
    - Propriété : `réversible`

---

### 💊 **Relations avec médicaments** (6 questions)

22. **Quel médicament cause la somnolence ?**
    - Attendu : `Paracétamol`
    - Propriété : `causéPar`

23. **Par quel médicament est causée l'hypoglycémie ?**
    - Attendu : `Insuline`
    - Propriété : `causéPar`

24. **Quel médicament provoque les nausées médicamenteuses ?**
    - Attendu : `Amoxicilline`
    - Propriété : `causéPar`

25. **Qui cause la somnolence ?**
    - Attendu : `Paracétamol`
    - Propriété : `causéPar`

26. **Quel est le médicament qui cause l'hypoglycémie ?**
    - Attendu : `Insuline`
    - Propriété : `causéPar`

27. **Quelle est la cause des nausées médicamenteuses ?**
    - Attendu : `Amoxicilline`
    - Propriété : `causéPar`

---

### 👤 **Relations avec patients** (3 questions)

28. **Quel patient est affecté par la somnolence ?**
    - Attendu : `Ali`
    - Propriété : `affectePatient`

29. **Qui est touché par l'hypoglycémie ?**
    - Attendu : `Ahmed`
    - Propriété : `affectePatient`

30. **Quel patient a des nausées médicamenteuses ?**
    - Attendu : `Fatma`
    - Propriété : `affectePatient`

---

## 🚀 PROCÉDURE DE TEST

### Étape 1 : **S'assurer que l'ontologie est à jour dans Fuseki**
Les effets secondaires sont déjà dans l'ontologie actuelle.

### Étape 2 : **Redémarrer Flask**
```powershell
cd Projet-webSemantique
.\venv311\Scripts\Activate.ps1
python app_medical.py
```

### Étape 3 : **Tester dans l'interface Angular**
- URL : http://localhost:4200/effet-secondaire-query
- Ou utiliser la page générique de recherche

---

## 📋 CHECKLIST FINALE

- [ ] Ontology.ttl à jour dans Fuseki
- [ ] Flask redémarré (port 5000)
- [ ] 30 questions testées
- [ ] Object properties résolus (noms de médicaments, patients, maladies)
- [ ] OPTIONAL blocks fonctionnels

**Prêt pour des questions intelligentes sur les effets secondaires ! ⚠️**
