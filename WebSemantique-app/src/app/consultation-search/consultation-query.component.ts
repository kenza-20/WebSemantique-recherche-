import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

interface ConsultationResult {
  entity?: string;
  count?: number;
  results?: any[];
  entity_type?: string;
  [key: string]: any;
}

interface ApiResponse {
  question: string;
  entity_type: string;
  entities: string[];
  total_results: number;
  results: ConsultationResult[];
}

@Component({
  selector: 'app-consultation-query',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './consultation-query.component.html',
  styleUrls: ['./consultation-query.component.css']
})
export class ConsultationQueryComponent {
  question: string = '';
  results: ApiResponse | null = null;
  loading: boolean = false;
  error: string | null = null;

  // Questions prédéfinies
  exampleQuestions = [
    "Quel médecin a effectué la consultation CONS-001 ?",
    "Quelle est la date de la consultation CONS-002 ?",
    "Quel patient concerne la consultation CONS-003 ?",
    "Quel traitement a été prescrit lors de CONS-002 ?",
    "La consultation CONS-003 est-elle une urgence ?",
    "Quel est le prix de la consultation CONS-001 ?",
    "Combien de temps dure la consultation CONS-003 ?",
    "Quel diagnostic a été posé lors de CONS-002 ?",
    "Quels symptômes ont été identifiés lors de CONS-001 ?",
    "À quelle heure commence la consultation CONS-002 ?"
  ];

  constructor(private http: HttpClient) {}

  onSearch() {
    console.log('🩺 Consultation Query - Question:', this.question);
    
    if (!this.question.trim()) {
      this.error = 'Veuillez entrer une question';
      return;
    }

    this.loading = true;
    this.error = null;
    this.results = null;

    this.http.post<ApiResponse>('http://localhost:5000/api/search', {
      question: this.question
    }).subscribe({
      next: (response) => {
        console.log('✅ Réponse reçue:', response);
        this.results = response;
        this.loading = false;
      },
      error: (error) => {
        console.error('❌ Erreur:', error);
        this.error = error.error?.error || 'Erreur lors de la recherche';
        this.loading = false;
      }
    });
  }

  useExample(exampleQuestion: string) {
    this.question = exampleQuestion;
    this.onSearch();
  }

  // Convertir les résultats plats en tableau de paires clé-valeur
  getProps(consultationResult: ConsultationResult): Array<{property: string, value: any}> {
    console.log('🔍 getProps input:', consultationResult);
    
    if (!consultationResult || !consultationResult.results) {
      console.log('⚠️ Pas de results dans consultationResult');
      return [];
    }

    const props: Array<{property: string, value: any}> = [];
    
    // consultationResult.results est un tableau d'objets
    for (const item of consultationResult.results) {
      console.log('📦 Processing item:', item);
      
      // Parcourir toutes les propriétés de l'objet sauf entity_type, count, entity
      for (const [key, value] of Object.entries(item)) {
        if (key !== 'entity_type' && key !== 'count' && key !== 'entity' && value !== undefined && value !== null && value !== '') {
          props.push({
            property: key,
            value: value
          });
          console.log(`  ✅ Added: ${key} = ${value}`);
        }
      }
    }
    
    console.log('📋 Final props:', props);
    return props;
  }

  // Traduction des noms de propriétés
  translateProperty(prop: string): string {
    const translations: { [key: string]: string } = {
      // Properties basiques
      'idConsultation': 'ID Consultation',
      'dateConsultation': 'Date',
      'heureDebut': 'Heure de début',
      'heureFin': 'Heure de fin',
      'dureeMinutes': 'Durée (minutes)',
      'motifConsultation': 'Motif',
      'diagnosticPosé': 'Diagnostic posé',
      'diagnosticPose': 'Diagnostic posé',
      'notesMedicales': 'Notes médicales',
      'examenClinique': 'Examen clinique',
      'prixConsultation': 'Prix',
      'urgence': 'Urgence',
      'typeConsultation': 'Type',
      'ordonnanceEmise': 'Ordonnance émise',
      
      // Relations
      'effectuéePar': 'Médecin',
      'effectueePar': 'Médecin',
      'concernePatient': 'Patient',
      'diagnostiqueMaladie': 'Maladie diagnostiquée',
      'identifieSymptome': 'Symptôme identifié',
      'aboutitTraitement': 'Traitement prescrit',
      'préconiseExamen': 'Examen préconisé',
      'preconiseExamen': 'Examen préconisé'
    };
    
    return translations[prop] || prop;
  }

  // Formater les valeurs
  formatValue(value: any): string {
    if (typeof value === 'boolean') {
      return value ? '✅ Oui' : '❌ Non';
    }
    if (typeof value === 'number') {
      return value.toString();
    }
    return value || 'Non spécifié';
  }

  // Compter le nombre total de propriétés
  getTotalProperties(): number {
    if (!this.results || !this.results.results) return 0;
    
    let total = 0;
    for (const consultationResult of this.results.results) {
      total += this.getProps(consultationResult).length;
    }
    return total;
  }
}
