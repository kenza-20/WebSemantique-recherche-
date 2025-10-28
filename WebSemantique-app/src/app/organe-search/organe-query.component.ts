import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

interface OrganeResult {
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
  results: OrganeResult[];
}

@Component({
  selector: 'app-organe-query',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './organe-query.component.html',
  styleUrls: ['./organe-query.component.css']
})
export class OrganeQueryComponent {
  question: string = '';
  results: ApiResponse | null = null;
  loading: boolean = false;
  error: string | null = null;

  // Questions prédéfinies
  exampleQuestions = [
    "Quel est le nom du coeur ?",
    "Quel est le système du coeur ?",
    "Quelle est la fonction du foie ?",
    "Où se situe le cerveau ?",
    "Où sont localisés les poumons ?",
    "Quel est le poids du coeur ?",
    "Combien pèse le foie ?",
    "Quelle est la vascularisation du coeur ?",
    "Quelle maladie affecte le coeur ?",
    "Quelles maladies touchent les poumons ?"
  ];

  constructor(private http: HttpClient) {}

  onSearch() {
    console.log('🫀 Organe Query - Question:', this.question);
    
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
  getProps(organeResult: OrganeResult): Array<{property: string, value: any}> {
    console.log('🔍 getProps input:', organeResult);
    
    if (!organeResult || !organeResult.results) {
      console.log('⚠️ Pas de results dans organeResult');
      return [];
    }

    const props: Array<{property: string, value: any}> = [];
    
    // organeResult.results est un tableau d'objets
    for (const item of organeResult.results) {
      console.log('📦 Processing item:', item);
      
      // Parcourir toutes les propriétés de l'objet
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
      'nomOrgane': 'Nom',
      'système': 'Système',
      'systeme': 'Système',
      'fonction': 'Fonction',
      'localisation': 'Localisation',
      'poidsOrgane': 'Poids (g)',
      'tailleApproximative': 'Taille',
      'vascularisation': 'Vascularisation',
      'innervation': 'Innervation',
      'affectéPar': 'Affecté par',
      'affectePar': 'Affecté par'
    };
    
    return translations[prop] || prop;
  }

  // Formater les valeurs
  formatValue(value: any): string {
    if (typeof value === 'number') {
      return value.toString() + ' g';
    }
    return value || 'Non spécifié';
  }

  // Compter le nombre total de propriétés
  getTotalProperties(): number {
    if (!this.results || !this.results.results) return 0;
    
    let total = 0;
    for (const organeResult of this.results.results) {
      total += this.getProps(organeResult).length;
    }
    return total;
  }
}
