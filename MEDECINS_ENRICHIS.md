# 🩺 Médecins - Données complètes à ajouter

## Instructions
Copiez ce code et remplacez les anciennes instances Dr_Benali et Dr_Karim dans `ontology.ttl`, puis ajoutez DrMartin.

## Code Turtle à ajouter/remplacer

```turtle
###  http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#Dr_Benali
untitled-ontology-5:Dr_Benali rdf:type owl:NamedIndividual ,
                                       untitled-ontology-5:Médecin ;
    untitled-ontology-5:nomMedecin "Benali" ;
    untitled-ontology-5:prenomMedecin "Karim" ;
    untitled-ontology-5:spécialité "Endocrinologue" ;
    untitled-ontology-5:numeroOrdre "78945" ;
    untitled-ontology-5:numeroLicence "LIC-003" ;
    untitled-ontology-5:annéesExpérience "20"^^xsd:int ;
    untitled-ontology-5:diplome "Doctorat en Endocrinologie" ;
    untitled-ontology-5:universitéDiplome "Université de Médecine de Tunis" ;
    untitled-ontology-5:telephoneMedecin "+216 71 234 567" ;
    untitled-ontology-5:emailMedecin "k.benali@clinique.tn" ;
    untitled-ontology-5:horairesConsultation "Lundi-Jeudi 10h-17h" ;
    untitled-ontology-5:tarifConsultation "50.0"^^xsd:float ;
    untitled-ontology-5:conventionné "true"^^xsd:boolean ;
    untitled-ontology-5:soigne untitled-ontology-5:Ahmed ;
    untitled-ontology-5:diagnostique untitled-ontology-5:Diabète ;
    untitled-ontology-5:prescrit untitled-ontology-5:Metformine .


###  http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#Dr_Karim
untitled-ontology-5:Dr_Karim rdf:type owl:NamedIndividual ,
                                      untitled-ontology-5:Médecin ;
    untitled-ontology-5:nomMedecin "Karim" ;
    untitled-ontology-5:prenomMedecin "Sami" ;
    untitled-ontology-5:spécialité "Médecin généraliste" ;
    untitled-ontology-5:numeroOrdre "56789" ;
    untitled-ontology-5:numeroLicence "LIC-002" ;
    untitled-ontology-5:annéesExpérience "12"^^xsd:int ;
    untitled-ontology-5:diplome "Doctorat en Médecine Générale" ;
    untitled-ontology-5:universitéDiplome "Faculté de Médecine de Sousse" ;
    untitled-ontology-5:telephoneMedecin "+216 73 456 789" ;
    untitled-ontology-5:emailMedecin "s.karim@cabinet.tn" ;
    untitled-ontology-5:horairesConsultation "Lundi-Samedi 8h-19h" ;
    untitled-ontology-5:tarifConsultation "30.0"^^xsd:float ;
    untitled-ontology-5:conventionné "true"^^xsd:boolean ;
    untitled-ontology-5:soigne untitled-ontology-5:Ali ;
    untitled-ontology-5:diagnostique untitled-ontology-5:Grippe ;
    untitled-ontology-5:prescrit untitled-ontology-5:Paracétamol .


###  http://www.semanticweb.org/riadh/ontologies/2025/8/untitled-ontology-5#DrMartin
untitled-ontology-5:DrMartin rdf:type owl:NamedIndividual ,
                                      untitled-ontology-5:Médecin ;
    untitled-ontology-5:nomMedecin "Martin" ;
    untitled-ontology-5:prenomMedecin "Jean" ;
    untitled-ontology-5:spécialité "Pneumologue" ;
    untitled-ontology-5:numeroOrdre "12345" ;
    untitled-ontology-5:numeroLicence "LIC-001" ;
    untitled-ontology-5:annéesExpérience "15"^^xsd:int ;
    untitled-ontology-5:diplome "Doctorat en Pneumologie" ;
    untitled-ontology-5:universitéDiplome "Université Paris-Descartes" ;
    untitled-ontology-5:telephoneMedecin "+33 1 23 45 67 89" ;
    untitled-ontology-5:emailMedecin "j.martin@hopital.fr" ;
    untitled-ontology-5:horairesConsultation "Lundi-Vendredi 9h-18h" ;
    untitled-ontology-5:tarifConsultation "60.0"^^xsd:float ;
    untitled-ontology-5:conventionné "true"^^xsd:boolean ;
    untitled-ontology-5:soigne untitled-ontology-5:Fatma ;
    untitled-ontology-5:diagnostique untitled-ontology-5:Asthme ;
    untitled-ontology-5:prescrit untitled-ontology-5:Paracétamol .
```

## Questions à tester

Après avoir uploadé l'ontologie mise à jour dans Fuseki, testez ces questions :

### Questions sur les propriétés
1. "Quelle est la spécialité du Dr Benali ?" → "Endocrinologue"
2. "Quelle est la spécialité de DrMartin ?" → "Pneumologue"
3. "Quel est le numéro d'ordre de Dr Karim ?" → "56789"
4. "Quel est le téléphone de DrMartin ?" → "+33 1 23 45 67 89"
5. "Quel est le tarif du Dr Benali ?" → "50.0"

### Questions sur les relations
6. "Qui soigne Ali ?" → "Dr_Karim"
7. "Qui soigne Ahmed ?" → "Dr_Benali"
8. "Qui soigne Fatma ?" → "DrMartin"
9. "Quel médecin prescrit Metformine ?" → "Dr_Benali"
10. "Quel médecin diagnostique Asthme ?" → "DrMartin"

## Note importante
- Les noms sont **Dr_Benali**, **Dr_Karim** et **DrMartin** (pas d'espace)
- Utilisez ces noms exacts dans vos questions
- Le NLP détectera "Dr", "Dr." ou "Docteur" automatiquement
