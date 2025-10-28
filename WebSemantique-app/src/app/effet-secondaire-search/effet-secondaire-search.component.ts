import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

interface EffetSecondaire {
  nom: string;
  description?: string;
  gravite?: string;
  frequence?: string;
  delai?: number;
  duree?: number;
  reversible?: boolean;
  arret?: boolean;
  symptomes?: string;
  medicament?: string;
  patient?: string;
  maladie?: string;
}

@Component({
  selector: 'app-effet-secondaire-search',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './effet-secondaire-search.component.html',
  styleUrls: ['./effet-secondaire-search.component.css']
})
export class EffetSecondaireSearchComponent implements OnInit {
  effets: EffetSecondaire[] = [];
  selectedEffet: EffetSecondaire | null = null;
  loading = false;
  error = '';
  searchQuery = '';

  private apiUrl = 'http://localhost:5000/api';

  constructor(private http: HttpClient) {}

  ngOnInit() {
    this.loadEffets();
  }

  loadEffets() {
    this.loading = true;
    this.error = '';
    
    this.http.get<any>(`${this.apiUrl}/effets-secondaires`).subscribe({
      next: (response) => {
        this.effets = response.effets || [];
        this.loading = false;
      },
      error: (err) => {
        this.error = 'Erreur lors du chargement des effets secondaires';
        console.error(err);
        this.loading = false;
      }
    });
  }

  selectEffet(effet: EffetSecondaire) {
    this.selectedEffet = effet;
  }

  clearSelection() {
    this.selectedEffet = null;
  }

  get filteredEffets() {
    if (!this.searchQuery) {
      return this.effets;
    }
    
    const query = this.searchQuery.toLowerCase();
    return this.effets.filter(e => 
      e.nom?.toLowerCase().includes(query) ||
      e.description?.toLowerCase().includes(query) ||
      e.gravite?.toLowerCase().includes(query) ||
      e.medicament?.toLowerCase().includes(query)
    );
  }

  getGraviteClass(gravite?: string): string {
    if (!gravite) return 'default';
    const g = gravite.toLowerCase();
    if (g.includes('mineure')) return 'mineure';
    if (g.includes('modérée') || g.includes('moderee')) return 'moderee';
    if (g.includes('sévère') || g.includes('severe')) return 'severe';
    if (g.includes('critique')) return 'critique';
    return 'default';
  }
}
