import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

interface MedecinResult {
  entity?: string;
  count?: number;
  results?: any[];
  entity_type?: string;
  [key: string]: any; // Index signature pour permettre les propriétés dynamiques
}

interface ApiResponse {
  question: string;
  entity_type: string;
  entities: string[];
  total_results: number;
  results: MedecinResult[];
}

@Component({
  selector: 'app-medecin-search',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './medecin-search.component.html',
  styleUrls: ['./medecin-search.component.css']
})
export class MedecinSearchComponent {
  question: string = '';
  results: ApiResponse | null = null;
  loading: boolean = false;
  error: string | null = null;

  // Questions prédéfinies pour faciliter les tests
  exampleQuestions = [
    "Quelle est la spécialité du Dr Benali ?",
    "Quel est le téléphone de Dr_Karim ?",
    "Qui soigne Ali ?",
    "Quel médecin prescrit Metformine ?",
    "Quel est le tarif de DrMartin ?",
    "Combien d'années d'expérience a Dr Karim ?",
    "Où a étudié DrMartin ?",
    "Quel médecin diagnostique le Diabète ?",
    "Quelles sont les horaires de Dr Benali ?",
    "Quel est l'email du Dr Karim ?"
  ];

  constructor(private http: HttpClient) {}

  onSearch() {
    console.log('🩺 Médecin Search - Question:', this.question);
    
    if (!this.question.trim()) {
      this.error = 'Veuillez entrer une question';
      return;
    }

    this.loading = true;
    this.error = null;
    this.results = null;

    this.http.post<ApiResponse>('http://localhost:5000/ask', {
      question: this.question
    }).subscribe({
      next: (response) => {
        console.log('✅ Médecin Response:', response);
        this.results = response;
        this.loading = false;
      },
      error: (err) => {
        console.error('❌ Médecin Error:', err);
        this.error = 'Erreur lors de la recherche : ' + (err.message || 'Erreur inconnue');
        this.loading = false;
      }
    });
  }

  useExampleQuestion(question: string) {
    this.question = question;
    this.onSearch();
  }

  getMedecinKeys(): string[] {
    if (!this.results || !this.results.results || this.results.results.length === 0) {
      return [];
    }
    // Si results contient des objets avec 'entity', utiliser ça
    if (this.results.results[0].entity) {
      return this.results.results.map(r => r.entity).filter((e): e is string => !!e);
    }
    // Sinon, utiliser les entités de la réponse principale
    return this.results.entities || [];
  }

  getProps(medecinName: string): any[] {
    console.log('🔍 getProps called with:', medecinName);
    console.log('📦 this.results:', this.results);
    
    if (!this.results || !this.results.results) {
      console.log('❌ No results');
      return [];
    }
    
    console.log('📋 results.results:', this.results.results);
    
    // Trouver le résultat correspondant à ce médecin
    const medecinResult = this.results.results.find(r => r.entity === medecinName);
    
    if (medecinResult && medecinResult.results) {
      console.log('✅ Found medecinResult.results:', medecinResult.results);
      
      // medecinResult.results est un tableau comme [{ "spécialité": "Endocrinologue" }]
      // Il faut le convertir en [{property: "spécialité", value: "Endocrinologue"}]
      const props: any[] = [];
      
      for (const resultItem of medecinResult.results) {
        // resultItem est { "spécialité": "Endocrinologue" }
        for (const key in resultItem) {
          if (resultItem.hasOwnProperty(key) && key !== 'entity_type' && key !== 'count' && key !== 'entity') {
            props.push({
              property: key,
              value: resultItem[key]
            });
          }
        }
      }
      
      console.log('✅ Converted props:', props);
      return props;
    }
    
    // Sinon, le format est plat - convertir en format property/value
    const flatResults = this.results.results;
    if (flatResults.length > 0) {
      const props: any[] = [];
      const firstResult = flatResults[0];
      
      console.log('📄 Flat result:', firstResult);
      
      for (const key in firstResult) {
        if (firstResult.hasOwnProperty(key) && key !== 'entity_type' && key !== 'count' && key !== 'entity') {
          props.push({
            property: key,
            value: firstResult[key]
          });
        }
      }
      
      console.log('✅ Converted props:', props);
      return props;
    }
    
    console.log('❌ No props found');
    return [];
  }

  formatProperty(key: string): string {
    // Formater les clés pour l'affichage
    const translations: { [key: string]: string } = {
      'nomMedecin': 'Nom',
      'prenomMedecin': 'Prénom',
      'spécialité': 'Spécialité',
      'numeroOrdre': 'N° Ordre',
      'numeroLicence': 'N° Licence',
      'annéesExpérience': 'Années d\'expérience',
      'diplome': 'Diplôme',
      'universitéDiplome': 'Université',
      'telephoneMedecin': 'Téléphone',
      'emailMedecin': 'Email',
      'horairesConsultation': 'Horaires',
      'tarifConsultation': 'Tarif (TND)',
      'conventionné': 'Conventionné',
      'soigne': 'Soigne',
      'diagnostique': 'Diagnostique',
      'prescrit': 'Prescrit'
    };
    return translations[key] || key;
  }
}
