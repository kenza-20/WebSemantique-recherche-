# 👨‍⚕️ Documentation - Médecins et Consultations

## 📋 Table des Matières

1. [Vue d'ensemble](#vue-densemble)
2. [Entité Médecin](#entité-médecin)
3. [Entité Consultation](#entité-consultation)
4. [Données Créées](#données-créées)
5. [Prochaines Étapes](#prochaines-étapes)

---

## 🎯 Vue d'ensemble

Deux nouvelles entités ont été ajoutées au système de recherche sémantique médical:

- **Médecin**: Praticiens médicaux diplômés autorisés à diagnostiquer et prescrire
- **Consultation**: Rencontres médicales entre médecins et patients

**Total ajouté:**
- 2 nouvelles classes
- 13 object properties (relations)
- 27 data properties (attributs)
- 3 instances de médecins
- 3 instances de consultations

---

## 👨‍⚕️ Entité Médecin

### Définition
Praticiens médicaux diplômés en médecine, autorisés à diagnostiquer et prescrire.

### Attributs (Data Properties) - 14 propriétés

| Attribut | Type | Description | Exemple |
|----------|------|-------------|---------|
| `idMedecin` | string | Identifiant unique | "MED001" |
| `nomMedecin` | string | Nom de famille | "Dupont" |
| `prenomMedecin` | string | Prénom | "Jean" |
| `spécialité` | enum | Spécialité médicale | "Médecin généraliste" |
| `numeroLicence` | string | Numéro de licence | "LIC123456" |
| `numeroOrdre` | string | Numéro d'ordre | "ORD789012" |
| `annéesExpérience` | integer | Années d'expérience | 15 |
| `diplome` | string | Diplôme obtenu | "Doctorat en Médecine" |
| `universitéDiplome` | string | Université | "Université Paris Descartes" |
| `telephoneMedecin` | string | Téléphone | "+33 1 23 45 67 89" |
| `emailMedecin` | string | Email | "dr.dupont@medecine.fr" |
| `horairesConsultation` | string | Horaires | "Lun-Ven 9h-18h" |
| `tarifConsultation` | float | Tarif en euros | 25.0 |
| `conventionné` | boolean | Secteur 1 ou 2 | true |

### Spécialités (Enum)
- **Médecin généraliste** - Soins primaires
- **Cardiologue** - Maladies cardiovasculaires
- **Pneumologue** - Maladies respiratoires
- **Dermatologue** - Maladies de la peau
- **Pédiatre** - Médecine des enfants
- **Neurologue** - Maladies du système nerveux
- **Endocrinologue** - Maladies hormonales
- **Chirurgien** - Interventions chirurgicales
- **ORL** - Oreilles, nez, gorge

### Relations (Object Properties) - 5 relations

| Relation | Domaine | Range | Description |
|----------|---------|-------|-------------|
| `diagnostique` | Médecin | Maladie | Maladies diagnostiquées |
| `prescrit` | Médecin | Traitement | Traitements prescrits |
| `soigne` | Médecin | Patient | Patients soignés |
| `ordonneExamen` | Médecin | ExamenMedical | Examens ordonnés |
| `effectueConsultation` | Médecin | Consultation | Consultations effectuées |

### Instances Créées - 3 médecins

#### 1. Dr Jean Dupont (MED001)
```turtle
untitled-ontology-5:DrDupont rdf:type owl:NamedIndividual ,
                                     untitled-ontology-5:Médecin ,
                                     untitled-ontology-5:Généraliste ;
                            untitled-ontology-5:soigne untitled-ontology-5:Ali ,
                                                        untitled-ontology-5:Fatma ;
                            untitled-ontology-5:diagnostique untitled-ontology-5:Grippe ;
                            untitled-ontology-5:prescrit untitled-ontology-5:Paracétamol ;
                            untitled-ontology-5:nomMedecin "Dupont" ;
                            untitled-ontology-5:prenomMedecin "Jean" ;
                            untitled-ontology-5:spécialité "Médecin généraliste" ;
                            untitled-ontology-5:annéesExpérience 15 ;
                            untitled-ontology-5:tarifConsultation 25.0 ;
                            untitled-ontology-5:conventionné "true"^^xsd:boolean .
```

**Caractéristiques:**
- **Spécialité**: Médecin généraliste
- **Expérience**: 15 ans
- **Diplôme**: Doctorat en Médecine Générale
- **Université**: Université Paris Descartes
- **Tarif**: 25€ (conventionné secteur 1)
- **Horaires**: Lun-Ven 9h-18h
- **Patients**: Ali, Fatma
- **Diagnostique**: Grippe
- **Prescrit**: Paracétamol

#### 2. Dr Sophie Martin (MED002)
**Caractéristiques:**
- **Spécialité**: Cardiologue
- **Expérience**: 20 ans
- **Diplôme**: Doctorat en Cardiologie
- **Université**: Université Lyon 1
- **Tarif**: 60€ (conventionné secteur 1)
- **Horaires**: Lun-Jeu 10h-17h
- **Patients**: Ahmed
- **Diagnostique**: Hypertension
- **Ordonne**: Électrocardiogramme

#### 3. Dr Marc Bernard (MED003)
**Caractéristiques:**
- **Spécialité**: Pneumologue
- **Expérience**: 12 ans
- **Diplôme**: Doctorat en Pneumologie
- **Université**: Université Bordeaux
- **Tarif**: 55€ (non conventionné secteur 2)
- **Horaires**: Mar-Sam 8h-16h
- **Patients**: Fatma
- **Diagnostique**: Asthme
- **Prescrit**: Ventoline
- **Ordonne**: Radiographie pulmonaire

---

## 📋 Entité Consultation

### Définition
Rencontre médicale entre un médecin et un patient pour diagnostic et soins.

### Attributs (Data Properties) - 13 propriétés

| Attribut | Type | Description | Exemple |
|----------|------|-------------|---------|
| `idConsultation` | string | Identifiant unique | "CONS001" |
| `dateConsultation` | date | Date de la consultation | "2025-01-15" |
| `heureDebut` | time | Heure de début | "09:30:00" |
| `heureFin` | time | Heure de fin | "10:00:00" |
| `dureeMinutes` | integer | Durée en minutes | 30 |
| `motifConsultation` | string | Raison de la visite | "Fièvre et maux de tête" |
| `diagnosticPosé` | string | Diagnostic établi | "Grippe saisonnière" |
| `notesMedicales` | string | Notes du médecin | "Température 38.5°C" |
| `examenClinique` | string | Examen réalisé | "Auscultation pulmonaire" |
| `prixConsultation` | float | Prix en euros | 25.0 |
| `urgence` | boolean | Consultation urgente | false |
| `typeConsultation` | enum | Type de visite | "Première visite" |
| `ordonnanceEmise` | boolean | Ordonnance délivrée | true |

### Types de Consultation (Enum)
- **Première visite** - Premier contact avec le médecin
- **Suivi** - Consultation de contrôle
- **Urgence** - Consultation urgente
- **Contrôle** - Vérification post-traitement

### Relations (Object Properties) - 6 relations

| Relation | Domaine | Range | Description |
|----------|---------|-------|-------------|
| `effectuéePar` | Consultation | Médecin | Médecin consultant |
| `concernePatient` | Consultation | Patient | Patient consulté |
| `diagnostiqueMaladie` | Consultation | Maladie | Maladie diagnostiquée |
| `identifieSymptome` | Consultation | Symptôme | Symptômes identifiés |
| `aboutitTraitement` | Consultation | Traitement | Traitement prescrit |
| `préconiseExamen` | Consultation | ExamenMedical | Examen préconisé |

### Instances Créées - 3 consultations

#### 1. Consultation001 - Première visite (Grippe)
```turtle
untitled-ontology-5:Consultation001 rdf:type owl:NamedIndividual ,
                                            untitled-ontology-5:Consultation ;
                                   untitled-ontology-5:effectuéePar untitled-ontology-5:DrDupont ;
                                   untitled-ontology-5:concernePatient untitled-ontology-5:Ali ;
                                   untitled-ontology-5:diagnostiqueMaladie untitled-ontology-5:Grippe ;
                                   untitled-ontology-5:identifieSymptome untitled-ontology-5:Fièvre ,
                                                                          untitled-ontology-5:MauxDeTête ;
                                   untitled-ontology-5:aboutitTraitement untitled-ontology-5:Paracétamol ;
                                   untitled-ontology-5:dateConsultation "2025-01-15"^^xsd:date ;
                                   untitled-ontology-5:dureeMinutes 30 ;
                                   untitled-ontology-5:typeConsultation "Première visite" ;
                                   untitled-ontology-5:urgence "false"^^xsd:boolean .
```

**Détails:**
- **Date**: 15 janvier 2025, 9h30-10h00
- **Médecin**: Dr Jean Dupont (Généraliste)
- **Patient**: Ali
- **Motif**: Fièvre et maux de tête depuis 2 jours
- **Diagnostic**: Grippe saisonnière
- **Symptômes**: Fièvre, Maux de tête
- **Traitement**: Paracétamol
- **Notes**: Température 38.5°C, symptômes grippaux typiques
- **Examen**: Auscultation pulmonaire normale, gorge légèrement rouge
- **Prix**: 25€
- **Type**: Première visite
- **Ordonnance**: Oui

#### 2. Consultation002 - Suivi (Hypertension)
**Détails:**
- **Date**: 20 janvier 2025, 14h00-14h45
- **Médecin**: Dr Sophie Martin (Cardiologue)
- **Patient**: Ahmed
- **Motif**: Suivi hypertension artérielle
- **Diagnostic**: Hypertension artérielle confirmée
- **Symptômes**: Fatigue, Maux de tête
- **Examen préconisé**: Électrocardiogramme
- **Notes**: Tension artérielle 150/95 mmHg
- **Examen**: Examen cardiovasculaire, ECG prescrit
- **Prix**: 60€
- **Type**: Suivi
- **Ordonnance**: Oui

#### 3. Consultation003 - Urgence (Asthme)
**Détails:**
- **Date**: 22 janvier 2025, 11h15-12h00
- **Médecin**: Dr Marc Bernard (Pneumologue)
- **Patient**: Fatma
- **Motif**: Crise d'asthme aiguë
- **Diagnostic**: Asthme avec exacerbation
- **Symptômes**: Essoufflement, Toux
- **Traitement**: Ventoline
- **Examen préconisé**: Radiographie pulmonaire
- **Notes**: Crise d'asthme modérée, Saturation O2 94%
- **Examen**: Auscultation avec sibilants bilatéraux
- **Prix**: 55€
- **Type**: Urgence
- **Urgence**: Oui
- **Ordonnance**: Oui

---

## 📊 Statistiques

| Métrique | Valeur |
|----------|--------|
| **Médecins** | 3 (Généraliste, Cardiologue, Pneumologue) |
| **Consultations** | 3 (Première visite, Suivi, Urgence) |
| **Object Properties** | 11 (5 pour Médecin, 6 pour Consultation) |
| **Data Properties** | 27 (14 pour Médecin, 13 pour Consultation) |
| **Relations créées** | 24 triplets RDF |
| **Lignes ajoutées** | ~250 lignes dans ontology.ttl |

---

## 🔗 Relations dans le Système

### Médecins → Patients
- Dr Dupont soigne Ali et Fatma
- Dr Martin soigne Ahmed
- Dr Bernard soigne Fatma

### Médecins → Maladies
- Dr Dupont diagnostique Grippe
- Dr Martin diagnostique Hypertension
- Dr Bernard diagnostique Asthme

### Médecins → Traitements
- Dr Dupont prescrit Paracétamol
- Dr Bernard prescrit Ventoline

### Médecins → Examens
- Dr Martin ordonne Électrocardiogramme
- Dr Bernard ordonne Radiographie pulmonaire

### Consultations → Tout
- Consultation001: Dr Dupont + Ali + Grippe + Paracétamol
- Consultation002: Dr Martin + Ahmed + Hypertension + ECG
- Consultation003: Dr Bernard + Fatma + Asthme + Ventoline + Radio

---

## 🚀 Prochaines Étapes

### 1. Backend Flask (API)
Créer les endpoints:
```python
GET  /api/medecins                    # Liste tous les médecins
GET  /api/medecin/<nom>               # Détails d'un médecin
GET  /api/consultations               # Liste toutes les consultations
GET  /api/consultation/<id>           # Détails d'une consultation
POST /api/search                      # Recherche sémantique
```

### 2. Module NLP
Ajouter la détection pour:
- Type d'entité: `medecin`, `consultation`
- Propriétés des médecins
- Propriétés des consultations
- Questions supportées (30+ nouvelles)

### 3. Interface Angular
Créer les composants:
- `medecin-search.component` - Liste et recherche de médecins
- `consultation-search.component` - Liste et recherche de consultations
- Ajouter les boutons dans la navigation

### 4. Tests
Créer `test_medecins_consultations.py`:
- Tests des endpoints API
- Tests de recherche sémantique
- Tests d'intégration

### 5. Documentation
Mettre à jour:
- `GUIDE_UTILISATION_COMPLET.md`
- `RESUME_COMPLET_PROJET.md`
- Ajouter exemples de questions

---

## ❓ Questions Supportées (Exemples)

### Médecins
- "Liste tous les médecins"
- "Quelle est la spécialité du Dr Dupont?"
- "Quel est le tarif du Dr Martin?"
- "Quels médecins sont conventionnés?"
- "Qui soigne Ali?"
- "Quel médecin diagnostique la Grippe?"
- "Quels sont les horaires du Dr Bernard?"

### Consultations
- "Liste toutes les consultations"
- "Quelle consultation a été effectuée par Dr Dupont?"
- "Quelles consultations concernent Ali?"
- "Quelle maladie a été diagnostiquée le 15 janvier?"
- "Quelles consultations sont des urgences?"
- "Quel traitement a été prescrit lors de Consultation001?"
- "Quels examens ont été préconisés?"

---

## 📁 Fichiers Modifiés

### Ontologie
- **`ontology.ttl`** (lignes 107-178, 376-519, 682-684, 1257-1405)
  - Object properties ajoutées
  - Data properties ajoutées
  - Classe Consultation ajoutée
  - 3 instances de médecins
  - 3 instances de consultations

---

## 🎯 Intégration Complète

Le système contient maintenant **8 entités principales**:

1. ✅ Médicament
2. ✅ Symptôme
3. ✅ Patient
4. ✅ Maladie
5. ✅ Organe
6. ✅ Effet Secondaire
7. ✅ **Médecin** ⭐ NOUVEAU
8. ✅ **Consultation** ⭐ NOUVEAU

**Total du système:**
- 8 entités
- 42 instances
- 47 data properties
- 24 object properties
- 60+ questions supportées (après implémentation complète)

---

**Ontologie complétée le 27 octobre 2025** 🎉

Les médecins et consultations sont maintenant intégrés dans l'ontologie!
Prochaine étape: Implémenter les endpoints API et le module NLP.
