import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MedicalSearchService } from '../services/medical-search.service';

@Component({
  selector: 'app-symptome-search',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './symptome-search.html',
  styleUrls: ['./symptome-search.css']
})
export class SymptomeSearchComponent implements OnInit {
  // Recherche
  searchQuery: string = '';
  searchResults: any = null;
  loading: boolean = false;
  error: string | null = null;

  // Liste des symptômes
  symptomes: any[] = [];
  loadingList: boolean = false;

  // Symptôme sélectionné
  selectedSymptome: any = null;
  loadingDetails: boolean = false;

  constructor(private medicalService: MedicalSearchService) {}

  ngOnInit() {
    this.loadSymptomesList();
  }

  /**
   * Charge la liste de tous les symptômes
   */
  loadSymptomesList() {
    this.loadingList = true;
    this.medicalService.getAllSymptomes().subscribe({
      next: (data: any) => {
        this.symptomes = data.symptomes || [];
        this.loadingList = false;
      },
      error: (err: any) => {
        console.error('Erreur chargement symptômes:', err);
        this.loadingList = false;
      }
    });
  }

  /**
   * Recherche sémantique
   */
  onSearch() {
    if (!this.searchQuery.trim()) return;

    this.loading = true;
    this.error = null;
    this.searchResults = null;
    this.selectedSymptome = null;

    this.medicalService.search(this.searchQuery).subscribe({
      next: (data: any) => {
        this.searchResults = data;
        this.loading = false;
        console.log('Résultats:', data);
      },
      error: (err: any) => {
        this.error = err.error?.error || 'Erreur de connexion à l\'API';
        this.loading = false;
        console.error('Erreur recherche:', err);
      }
    });
  }

  /**
   * Sélectionne un symptôme pour voir ses détails
   */
  selectSymptome(nom: string) {
    this.loadingDetails = true;
    this.selectedSymptome = null;

    this.medicalService.getSymptomeDetails(nom).subscribe({
      next: (data: any) => {
        this.selectedSymptome = data;
        this.loadingDetails = false;
      },
      error: (err: any) => {
        console.error('Erreur détails symptôme:', err);
        this.loadingDetails = false;
      }
    });
  }

  /**
   * Réinitialise la recherche
   */
  resetSearch() {
    this.searchQuery = '';
    this.searchResults = null;
    this.error = null;
    this.selectedSymptome = null;
  }

  /**
   * Vérifie si les résultats sont pour des symptômes
   */
  isSymptomeResults(): boolean {
    return this.searchResults?.entity_type === 'symptome';
  }

  /**
   * Retourne les clés d'un objet pour l'affichage
   */
  objectKeys(obj: any): string[] {
    return Object.keys(obj);
  }
}
