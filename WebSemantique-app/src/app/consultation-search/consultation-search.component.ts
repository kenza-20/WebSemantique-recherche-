import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

interface Consultation {
  date?: string;
  heureDebut?: string;
  duree?: number;
  medecin?: string;
  patient?: string;
  maladie?: string;
  type?: string;
  prix?: number;
  urgence?: boolean;
  motif?: string;
  diagnostic?: string;
  notes?: string;
  examen?: string;
  ordonnance?: boolean;
  symptome?: string;
  traitement?: string;
}

@Component({
  selector: 'app-consultation-search',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './consultation-search.component.html',
  styleUrls: ['./consultation-search.component.css']
})
export class ConsultationSearchComponent implements OnInit {
  consultations: Consultation[] = [];
  selectedConsultation: Consultation | null = null;
  loading = false;
  error = '';
  searchQuery = '';

  private apiUrl = 'http://localhost:5000/api';

  constructor(private http: HttpClient) {}

  ngOnInit() {
    this.loadConsultations();
  }

  loadConsultations() {
    this.loading = true;
    this.error = '';
    
    this.http.get<any>(`${this.apiUrl}/consultations`).subscribe({
      next: (response) => {
        this.consultations = response.consultations || [];
        this.loading = false;
      },
      error: (err) => {
        this.error = 'Erreur lors du chargement des consultations';
        console.error(err);
        this.loading = false;
      }
    });
  }

  selectConsultation(consultation: Consultation) {
    this.selectedConsultation = consultation;
  }

  clearSelection() {
    this.selectedConsultation = null;
  }

  get filteredConsultations() {
    if (!this.searchQuery) {
      return this.consultations;
    }
    
    const query = this.searchQuery.toLowerCase();
    return this.consultations.filter(c => 
      c.medecin?.toLowerCase().includes(query) ||
      c.patient?.toLowerCase().includes(query) ||
      c.type?.toLowerCase().includes(query) ||
      c.maladie?.toLowerCase().includes(query)
    );
  }

  getTypeClass(type?: string): string {
    if (!type) return 'default';
    const t = type.toLowerCase();
    if (t.includes('première') || t.includes('premiere')) return 'premiere';
    if (t.includes('suivi')) return 'suivi';
    if (t.includes('urgence')) return 'urgence';
    if (t.includes('contrôle') || t.includes('controle')) return 'controle';
    return 'default';
  }

  formatDate(date?: string): string {
    if (!date) return 'Non spécifié';
    const d = new Date(date);
    return d.toLocaleDateString('fr-FR', { day: '2-digit', month: 'long', year: 'numeric' });
  }
}
