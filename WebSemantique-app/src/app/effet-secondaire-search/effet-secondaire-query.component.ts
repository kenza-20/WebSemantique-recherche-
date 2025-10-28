import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

interface EffetSecondaireResult {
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
  results: EffetSecondaireResult[];
}

@Component({
  selector: 'app-effet-secondaire-query',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './effet-secondaire-query.component.html',
  styleUrls: ['./effet-secondaire-query.component.css']
})
export class EffetSecondaireQueryComponent {
  question: string = '';
  results: ApiResponse | null = null;
  loading: boolean = false;
  error: string | null = null;

  // Questions prédéfinies
  exampleQuestions = [
    "Quelle est la description de l'hypoglycémie ?",
    "Quelle est la gravité de la somnolence ?",
    "Quelle est la fréquence de l'hypoglycémie ?",
    "Quel est le délai d'apparition de la somnolence ?",
    "Combien de temps dure l'hypoglycémie ?",
    "La somnolence est-elle réversible ?",
    "L'hypoglycémie nécessite-t-elle l'arrêt du traitement ?",
    "Quel médicament cause la somnolence ?",
    "Par quel médicament est causée l'hypoglycémie ?",
    "Quel patient est affecté par la somnolence ?"
  ];

  constructor(private http: HttpClient) {}

  onSearch() {
    console.log('⚠️ Effet Secondaire Query - Question:', this.question);
    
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
  getProps(effetResult: EffetSecondaireResult): Array<{property: string, value: any}> {
    console.log('🔍 getProps input:', effetResult);
    
    if (!effetResult || !effetResult.results) {
      console.log('⚠️ Pas de results dans effetResult');
      return [];
    }

    const props: Array<{property: string, value: any}> = [];
    
    // effetResult.results est un tableau d'objets
    for (const item of effetResult.results) {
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
      'nomEffet': 'Nom',
      'description': 'Description',
      'gravitéEffet': 'Gravité',
      'graviteEffet': 'Gravité',
      'fréquence': 'Fréquence',
      'frequence': 'Fréquence',
      'délaiApparition': 'Délai d\'apparition (h)',
      'delaiApparition': 'Délai d\'apparition (h)',
      'duréeTypique': 'Durée typique (h)',
      'dureeTypique': 'Durée typique (h)',
      'réversible': 'Réversible',
      'reversible': 'Réversible',
      'nécessiteArrêtTraitement': 'Nécessite arrêt traitement',
      'necessiteArretTraitement': 'Nécessite arrêt traitement',
      'symptomesAssociés': 'Symptômes associés',
      'symptomesAssocies': 'Symptômes associés',
      'causéPar': 'Causé par',
      'causePar': 'Causé par',
      'affectePatient': 'Affecte patient',
      'peutConduireA': 'Peut conduire à'
    };
    
    return translations[prop] || prop;
  }

  // Formater les valeurs
  formatValue(value: any): string {
    if (typeof value === 'boolean') {
      return value ? '✅ Oui' : '❌ Non';
    }
    if (typeof value === 'number') {
      return value.toString() + ' h';
    }
    return value || 'Non spécifié';
  }

  // Compter le nombre total de propriétés
  getTotalProperties(): number {
    if (!this.results || !this.results.results) return 0;
    
    let total = 0;
    for (const effetResult of this.results.results) {
      total += this.getProps(effetResult).length;
    }
    return total;
  }
}
