# 🩺 CONSULTATIONS - Guide de Test Complet

## ✅ CORRECTIONS EFFECTUÉES

### 1. **Ontologie** (ontology.ttl)
- ✅ **Consultation001** : DrDupont → **Dr_Karim** (Médecin Généraliste, 30 TND)
- ✅ **Consultation002** : DrMartin → **Dr_Benali** (Endocrinologue, 50 TND)
  - Maladie : Hypertension → **Diabète**
  - Traitement : → **Metformine**
  - Notes : HbA1c 7.2%, glycémie 1.45 g/L
- ✅ **Consultation003** : DrBernard → **DrMartin** (Pneumologue, 60 EUR)
  - Traitement : Ventoline → **Paracétamol**

### 2. **Backend NLP** (nlp_medicament_symptome.py)
- ✅ **build_consultation_query()** : Ajout de blocs OPTIONAL pour chaque propriété
- ✅ **Object Property Resolution** : Résolution automatique des noms lisibles
  - `effectuéePar` → Nom complet du médecin (Dr_Karim → "Karim")
  - `concernePatient` → Nom du patient (Ali)
  - `diagnostiqueMaladie` → Nom de la maladie (Grippe)
  - `identifieSymptome` → Nom du symptôme (Fièvre)
  - `aboutitTraitement` → Nom du médicament (Paracétamol)
  - `préconiseExamen` → Nom de l'examen
- ✅ **Extraction d'entités** : Reconnaissance des IDs et noms complets
  - `CONS-001`, `cons001`, `Consultation001` → Consultation001
  - `CONS-002`, `cons002`, `Consultation002` → Consultation002
  - `CONS-003`, `cons003`, `Consultation003` → Consultation003

---

## 🧪 QUESTIONS DE TEST (25 questions)

### 📅 **Propriétés temporelles** (5 questions)

1. **Quelle est la date de la consultation CONS-001 ?**
   - Attendu : `2025-01-15`
   - Propriété : `dateConsultation`

2. **À quelle heure commence la consultation CONS-002 ?**
   - Attendu : `14:00:00`
   - Propriété : `heureDebut`

3. **Quelle est l'heure de fin de la consultation CONS-001 ?**
   - Attendu : `10:00:00`
   - Propriété : `heureFin`

4. **Combien de temps dure la consultation CONS-003 ?**
   - Attendu : `45` (minutes)
   - Propriété : `dureeMinutes`

5. **Quelle est la date de la consultation Consultation002 ?**
   - Attendu : `2025-01-20`
   - Propriété : `dateConsultation`
   - Note : Test avec nom complet

---

### 📝 **Propriétés descriptives** (6 questions)

6. **Quel est le motif de la consultation CONS-001 ?**
   - Attendu : `Fièvre et maux de tête depuis 2 jours`
   - Propriété : `motifConsultation`

7. **Quel diagnostic a été posé lors de la consultation CONS-002 ?**
   - Attendu : `Diabète type 2 confirmé`
   - Propriété : `diagnosticPosé`

8. **Quelles sont les notes médicales de la consultation CONS-002 ?**
   - Attendu : `Glycémie à jeun 1.45 g/L, HbA1c 7.2%...`
   - Propriété : `notesMedicales`

9. **Quel examen clinique a été réalisé lors de CONS-001 ?**
   - Attendu : `Auscultation pulmonaire, prise de température`
   - Propriété : `examenClinique`

10. **Quel est le type de consultation CONS-003 ?**
    - Attendu : `Urgence`
    - Propriété : `typeConsultation`

11. **Quelle est l'ID de la consultation Consultation001 ?**
    - Attendu : `CONS-001`
    - Propriété : `idConsultation`

---

### 💰 **Propriétés financières** (3 questions)

12. **Quel est le prix de la consultation CONS-001 ?**
    - Attendu : `30.0` TND
    - Propriété : `prixConsultation`

13. **Combien coûte la consultation CONS-002 ?**
    - Attendu : `50.0` TND
    - Propriété : `prixConsultation`

14. **Quel est le tarif de la consultation CONS-003 ?**
    - Attendu : `60.0` EUR
    - Propriété : `prixConsultation`

---

### ✅ **Propriétés booléennes** (3 questions)

15. **La consultation CONS-003 est-elle une urgence ?**
    - Attendu : `true`
    - Propriété : `urgence`

16. **La consultation CONS-001 est-elle une urgence ?**
    - Attendu : `false`
    - Propriété : `urgence`

17. **Une ordonnance a-t-elle été émise lors de CONS-002 ?**
    - Attendu : `true`
    - Propriété : `ordonnanceEmise`

---

### 👨‍⚕️ **Relations avec médecins** (3 questions)

18. **Quel médecin a effectué la consultation CONS-001 ?**
    - Attendu : `Karim` ou `Dr_Karim`
    - Propriété : `effectuéePar`

19. **Qui a réalisé la consultation CONS-002 ?**
    - Attendu : `Benali` ou `Dr_Benali`
    - Propriété : `effectuéePar`

20. **Quel docteur a effectué la consultation CONS-003 ?**
    - Attendu : `Martin` ou `DrMartin`
    - Propriété : `effectuéePar`

---

### 👤 **Relations avec patients** (2 questions)

21. **Quel patient concerne la consultation CONS-001 ?**
    - Attendu : `Ali`
    - Propriété : `concernePatient`

22. **Qui est le patient de la consultation CONS-003 ?**
    - Attendu : `Fatma`
    - Propriété : `concernePatient`

---

### 🦠 **Relations avec maladies et symptômes** (3 questions)

23. **Quelle maladie a été diagnostiquée lors de la consultation CONS-001 ?**
    - Attendu : `Grippe` ou `Grippe saisonnière`
    - Propriété : `diagnostiqueMaladie`

24. **Quels symptômes ont été identifiés lors de la consultation CONS-001 ?**
    - Attendu : `Fièvre`, `MauxDeTête` (2 résultats)
    - Propriété : `identifieSymptome`

25. **Quels symptômes concerne la consultation CONS-003 ?**
    - Attendu : `Essoufflement`, `Toux` (2 résultats)
    - Propriété : `identifieSymptome`

---

## 🚀 PROCÉDURE DE TEST

### Étape 1 : **Re-upload ontology.ttl dans Fuseki**
```bash
# Accéder à l'interface Fuseki
http://localhost:3030

# Actions :
1. Supprimer le dataset "myDataset"
2. Créer un nouveau dataset "myDataset"
3. Upload "ontology.ttl"
4. Vérifier : 3 consultations présentes
```

### Étape 2 : **Redémarrer l'application Flask**
```powershell
cd Projet-webSemantique
.\venv311\Scripts\Activate.ps1
python app_medical.py
```

### Étape 3 : **Tester dans l'interface Angular**
```bash
# Terminal 1 : Backend Flask (port 5001)
python app_medical.py

# Terminal 2 : Frontend Angular (port 4200)
cd WebSemantique-app
ng serve
```

### Étape 4 : **Exécuter les 25 questions**
- Ouvrir http://localhost:4200
- Taper chaque question dans le formulaire
- Vérifier les résultats attendus

---

## 📊 STRUCTURE DES DONNÉES

### Consultation001 (Ali + Dr_Karim → Grippe)
```turtle
Consultation001
  dateConsultation: "2025-01-15"^^xsd:date
  heureDebut: "09:30:00"^^xsd:time
  heureFin: "10:00:00"^^xsd:time
  dureeMinutes: "30"^^xsd:int
  motifConsultation: "Fièvre et maux de tête depuis 2 jours"
  diagnosticPosé: "Grippe saisonnière"
  examenClinique: "Auscultation pulmonaire, prise de température"
  prixConsultation: "30.0"^^xsd:float
  urgence: "false"^^xsd:boolean
  typeConsultation: "Première visite"
  ordonnanceEmise: "true"^^xsd:boolean
  effectuéePar → Dr_Karim
  concernePatient → Ali
  diagnostiqueMaladie → Grippe
  identifieSymptome → Fièvre, MauxDeTête
  aboutitTraitement → Paracétamol
```

### Consultation002 (Ahmed + Dr_Benali → Diabète)
```turtle
Consultation002
  dateConsultation: "2025-01-20"^^xsd:date
  heureDebut: "14:00:00"^^xsd:time
  heureFin: "14:30:00"^^xsd:time
  dureeMinutes: "30"^^xsd:int
  motifConsultation: "Suivi diabète, fatigue persistante"
  diagnosticPosé: "Diabète type 2 confirmé"
  notesMedicales: "Glycémie à jeun 1.45 g/L, HbA1c 7.2%..."
  prixConsultation: "50.0"^^xsd:float
  urgence: "false"^^xsd:boolean
  typeConsultation: "Suivi"
  ordonnanceEmise: "true"^^xsd:boolean
  effectuéePar → Dr_Benali
  concernePatient → Ahmed
  diagnostiqueMaladie → Diabète
  identifieSymptome → Fatigue
  aboutitTraitement → Metformine
```

### Consultation003 (Fatma + DrMartin → Asthme)
```turtle
Consultation003
  dateConsultation: "2025-01-22"^^xsd:date
  heureDebut: "18:00:00"^^xsd:time
  heureFin: "18:45:00"^^xsd:time
  dureeMinutes: "45"^^xsd:int
  motifConsultation: "Crise d'asthme, essoufflement sévère"
  diagnosticPosé: "Asthme aigu"
  examenClinique: "Auscultation thoracique, mesure du débit expiratoire"
  prixConsultation: "60.0"^^xsd:float
  urgence: "true"^^xsd:boolean
  typeConsultation: "Urgence"
  ordonnanceEmise: "true"^^xsd:boolean
  effectuéePar → DrMartin
  concernePatient → Fatma
  diagnostiqueMaladie → Asthme
  identifieSymptome → Essoufflement, Toux
  aboutitTraitement → Paracétamol
```

---

## 🎯 RÉSUMÉ DES AMÉLIORATIONS

### Backend (nlp_medicament_symptome.py)
1. ✅ **build_consultation_query()** : Blocs OPTIONAL pour toutes les propriétés
2. ✅ **Object Property Resolution** : Résolution automatique des noms lisibles
   - Médecins : `?medecin → prenomMedecin + nomMedecin`
   - Patients : `?patient → aNom`
   - Maladies : `?maladie → nomMaladie`
   - Symptômes : `?symptome → aNomS`
   - Traitements : `?traitement → aNomT`
3. ✅ **Extraction d'entités** : Support des IDs et noms complets
   - `CONS-001`, `cons001`, `Consultation001` → Consultation001

### Ontologie (ontology.ttl)
1. ✅ **Consultation001** : Dr_Karim (Généraliste, 30 TND, Grippe)
2. ✅ **Consultation002** : Dr_Benali (Endocrinologue, 50 TND, Diabète + Metformine)
3. ✅ **Consultation003** : DrMartin (Pneumologue, 60 EUR, Asthme)
4. ✅ **XSD Types** : `xsd:date`, `xsd:time`, `xsd:int`, `xsd:float`, `xsd:boolean`
5. ✅ **Cohérence médicale** : Diabète → Endocrinologue, Asthme → Pneumologue

---

## ✨ TESTS AVANCÉS

### Variations de formulation
- "consultation CONS-001" ✅
- "consultation cons001" ✅
- "consultation Consultation001" ✅
- "la consultation 001" ✅
- "consultation numéro 2" ⚠️ (nécessite traitement des nombres)

### Propriétés multiples
- "Quelle est la date et le prix de CONS-001 ?" → 2 propriétés
- "Qui a effectué CONS-002 et quel patient ?" → 2 relations

### Relations inverses
- "Quelles consultations a effectuées Dr_Karim ?" → Consultation001
- "Quelles consultations concerne le patient Ali ?" → Consultation001

---

## 📋 CHECKLIST FINALE

- [ ] Ontology.ttl re-uploadé dans Fuseki
- [ ] Flask redémarré (port 5001)
- [ ] Angular lancé (port 4200)
- [ ] 25 questions testées
- [ ] Object properties résolus (noms lisibles)
- [ ] OPTIONAL blocks fonctionnels
- [ ] IDs reconnus (CONS-001, cons001)
- [ ] Noms complets reconnus (Consultation001)

**Prêt pour une expérience consultation intelligente ! 🚀**
