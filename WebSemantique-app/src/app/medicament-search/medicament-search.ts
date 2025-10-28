import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MedicalSearchService } from '../services/medical-search.service';

@Component({
  selector: 'app-medicament-search',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './medicament-search.html',
  styleUrls: ['./medicament-search.css']
})
export class MedicamentSearchComponent implements OnInit {
  // Recherche
  searchQuery: string = '';
  searchResults: any = null;
  loading: boolean = false;
  error: string | null = null;

  // Liste des médicaments
  medicaments: any[] = [];
  loadingList: boolean = false;

  // Médicament sélectionné
  selectedMedicament: any = null;
  loadingDetails: boolean = false;

  constructor(private medicalService: MedicalSearchService) {}

  ngOnInit() {
    this.loadMedicamentsList();
  }

  /**
   * Charge la liste de tous les médicaments
   */
  loadMedicamentsList() {
    this.loadingList = true;
    this.medicalService.getAllMedicaments().subscribe({
      next: (data) => {
        this.medicaments = data.medicaments || [];
        this.loadingList = false;
      },
      error: (err) => {
        console.error('Erreur chargement médicaments:', err);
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
    this.selectedMedicament = null;

    this.medicalService.search(this.searchQuery).subscribe({
      next: (data) => {
        this.searchResults = data;
        this.loading = false;
        console.log('Résultats:', data);
      },
      error: (err) => {
        this.error = err.error?.error || 'Erreur de connexion à l\'API';
        this.loading = false;
        console.error('Erreur recherche:', err);
      }
    });
  }

  /**
   * Sélectionne un médicament pour voir ses détails
   */
  selectMedicament(nom: string) {
    this.loadingDetails = true;
    this.selectedMedicament = null;

    this.medicalService.getMedicamentDetails(nom).subscribe({
      next: (data) => {
        this.selectedMedicament = data;
        this.loadingDetails = false;
      },
      error: (err) => {
        console.error('Erreur détails médicament:', err);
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
    this.selectedMedicament = null;
  }

  /**
   * Vérifie si les résultats sont pour des médicaments
   */
  isMedicamentResults(): boolean {
    return this.searchResults?.entity_type === 'medicament';
  }

  /**
   * Récupère les résultats formatés
   */
  getFormattedResults(): any[] {
    if (!this.searchResults?.results) return [];
    
    const allResults: any[] = [];
    this.searchResults.results.forEach((resultSet: any) => {
      if (resultSet.results) {
        allResults.push(...resultSet.results);
      }
    });
    
    return allResults;
  }

  /**
   * Retourne les clés d'un objet pour l'affichage
   */
  objectKeys(obj: any): string[] {
    return Object.keys(obj);
  }
}
