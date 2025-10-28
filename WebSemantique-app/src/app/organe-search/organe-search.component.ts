import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

interface Organe {
  nom: string;
  systeme?: string;
  fonction?: string;
  localisation?: string;
  poids?: number;
  taille?: string;
  vascularisation?: string;
  innervation?: string;
  maladie?: string;
}

@Component({
  selector: 'app-organe-search',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './organe-search.component.html',
  styleUrls: ['./organe-search.component.css']
})
export class OrganeSearchComponent implements OnInit {
  organes: Organe[] = [];
  selectedOrgane: Organe | null = null;
  loading = false;
  error = '';
  searchQuery = '';

  private apiUrl = 'http://localhost:5000/api';

  constructor(private http: HttpClient) {}

  ngOnInit() {
    this.loadOrganes();
  }

  loadOrganes() {
    this.loading = true;
    this.error = '';
    
    this.http.get<any>(`${this.apiUrl}/organes`).subscribe({
      next: (response) => {
        this.organes = response.organes || [];
        this.loading = false;
      },
      error: (err) => {
        this.error = 'Erreur lors du chargement des organes';
        console.error(err);
        this.loading = false;
      }
    });
  }

  selectOrgane(organe: Organe) {
    this.selectedOrgane = organe;
  }

  clearSelection() {
    this.selectedOrgane = null;
  }

  get filteredOrganes() {
    if (!this.searchQuery) {
      return this.organes;
    }
    
    const query = this.searchQuery.toLowerCase();
    return this.organes.filter(o => 
      o.nom?.toLowerCase().includes(query) ||
      o.systeme?.toLowerCase().includes(query) ||
      o.fonction?.toLowerCase().includes(query)
    );
  }
}
