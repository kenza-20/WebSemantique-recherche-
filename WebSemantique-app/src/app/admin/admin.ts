import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule, ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { NotificationService } from '../services/notification.service';

@Component({
  selector: 'app-admin',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, FormsModule],
  templateUrl: './admin.html',
  styleUrls: ['./admin.css']
})
export class AdminComponent implements OnInit {
  backend = 'http://localhost:5000';
  health: { status: string, triples?: number, detail?: string } | null = null;
  maladies: Array<any> = [];
  traitements: Array<any> = [];
  impacts: Array<any> = [];
  descriptions: { [name: string]: string | null } = {};

  // Reactive forms
  maladieForm!: FormGroup;
  traitementForm!: FormGroup;
  impactForm!: FormGroup;

  // Editing state for impacts
  editingImpact: { name: string, niveauImpact: string } | null = null;

  // AI suggestion for new impact
  impactSuggestion: { niveau: string, confidence?: number, source?: string } | null = null;

  // Semantic search (Impacts)
  semanticQuestion: string = '';
  semanticSparql: string | null = null;
  semanticResponse: any = null;
  semanticLoading: boolean = false;
  
  // Semantic search (Environnements)
  envSemanticQuestion: string = '';
  envSemanticSparql: string | null = null;
  envSemanticResponse: any = null;
  envSemanticLoading: boolean = false;

  // Pending deletion
  pendingDelete: { type: 'maladie' | 'traitement' | 'impact'; name: string } | null = null;

  constructor(private http: HttpClient, private fb: FormBuilder, public notify: NotificationService) {}

  ngOnInit(): void {
    this.maladieForm = this.fb.group({
      name: ['', [Validators.required, Validators.pattern(/^[^\s]+$/)]],
      gravite: ['']
    });

    this.traitementForm = this.fb.group({
      name: ['', [Validators.required, Validators.pattern(/^[^\s]+$/)]],
      label: ['']
    });

    this.impactForm = this.fb.group({
      name: ['', [Validators.required, Validators.pattern(/^[^\s]+$/)]],
      niveauImpact: ['']
    });

    this.checkHealth();
    this.loadMaladies();
    this.loadTraitements();
    this.loadImpacts();
  }

  // Check backend health
  checkHealth() {
    this.http.get<any>(`${this.backend}/health`).subscribe({
      next: (d) => this.health = d,
      error: (e) => this.health = { status: 'unavailable', detail: e.error?.detail || e.message }
    });
  }

  // Load maladies
  loadMaladies() {
    this.http.get<any[]>(`${this.backend}/maladies`).subscribe({
      next: (d) => this.maladies = d,
      error: (e) => { console.warn('maladies load error', e); this.notify.show('error', 'Impossible de charger les maladies'); }
    });
  }

  // Create maladie
  createMaladie() {
    if (this.maladieForm.invalid) {
      this.notify.show('error', 'Formulaire invalide. Vérifiez les champs.');
      return;
    }
    const name = this.maladieForm.value.name.trim();
    if (this.maladies.some(m => m.name.toLowerCase() === name.toLowerCase())) {
      this.notify.show('error', `La maladie '${name}' existe déjà.`);
      return;
    }
    const body = { name, 'gravitéMaladie': this.maladieForm.value.gravite };
    this.http.post<any>(`${this.backend}/maladie`, body).subscribe({
      next: () => { this.maladieForm.reset(); this.loadMaladies(); this.notify.show('success', 'Maladie créée'); },
      error: (e) => this.notify.show('error', 'Erreur création maladie: ' + (e.error?.error || e.message))
    });
  }

  // Generate description
  describeMaladie(name: string) {
    if (this.descriptions[name]) return;
    this.descriptions[name] = null; // loading
    this.http.post<any>(`${this.backend}/ai/describe-maladie`, { maladie: name }).subscribe({
      next: (d) => { this.descriptions[name] = d.description || 'Aucune description reçue.'; },
      error: (e) => {
        this.descriptions[name] = `Erreur: ${(e.error?.error || e.message)}`;
        this.notify.show('error', 'Impossible de générer la description');
      }
    });
  }

  // Request deletion
  requestDelete(type: 'maladie' | 'traitement' | 'impact', name: string) {
    this.pendingDelete = { type, name };
  }

  cancelDelete() {
    this.pendingDelete = null;
  }

  confirmDelete() {
    if (!this.pendingDelete) return;
    const { type, name } = this.pendingDelete;
    this.pendingDelete = null;

    let url = '';
    if (type === 'maladie') url = `${this.backend}/maladie/${name}`;
    else if (type === 'traitement') url = `${this.backend}/traitement/${name}`;
    else if (type === 'impact') url = `${this.backend}/impact/${name}`;

    this.http.delete<any>(url).subscribe({
      next: () => {
        if (type === 'maladie') this.loadMaladies();
        else if (type === 'traitement') this.loadTraitements();
        else if (type === 'impact') this.loadImpacts();

        this.notify.show('success', `${type.charAt(0).toUpperCase() + type.slice(1)} '${name}' supprimé(e)`);
      },
      error: (e) => this.notify.show('error', 'Erreur suppression: ' + (e.error?.error || e.message))
    });
  }

  // Load traitements
  loadTraitements() {
    this.http.get<any[]>(`${this.backend}/traitements`).subscribe({
      next: (d) => this.traitements = d,
      error: (e) => { console.warn('traitements load error', e); this.notify.show('error', 'Impossible de charger les traitements'); }
    });
  }

  createTraitement() {
    if (this.traitementForm.invalid) {
      this.notify.show('error', 'Formulaire invalide. Vérifiez les champs.');
      return;
    }
    const name = this.traitementForm.value.name.trim();
    if (this.traitements.some(t => t.name.toLowerCase() === name.toLowerCase())) {
      this.notify.show('error', `Le traitement '${name}' existe déjà.`);
      return;
    }
    const body: any = { name, aNomT: this.traitementForm.value.label };
    this.http.post<any>(`${this.backend}/traitement`, body).subscribe({
      next: () => { this.traitementForm.reset(); this.loadTraitements(); this.notify.show('success', 'Traitement créé'); },
      error: (e) => this.notify.show('error', 'Erreur création traitement: ' + (e.error?.error || e.message))
    });
  }

  // Load impacts
  loadImpacts() {
    this.http.get<any[]>(`${this.backend}/impacts`).subscribe({
      next: (d) => this.impacts = d,
      error: (e) => { console.warn('impacts load error', e); this.notify.show('error', 'Impossible de charger les impacts'); }
    });
  }

  createImpact() {
    if (this.impactForm.invalid) {
      this.notify.show('error', 'Formulaire invalide. Vérifiez les champs.');
      return;
    }
    const name = this.impactForm.value.name.trim();
    if (this.impacts.some(i => i.name.toLowerCase() === name.toLowerCase())) {
      this.notify.show('error', `L'impact '${name}' existe déjà.`);
      return;
    }
    const body = { name, niveauImpact: this.impactForm.value.niveauImpact };
    this.http.post<any>(`${this.backend}/impact`, body).subscribe({
      next: () => { this.impactForm.reset(); this.loadImpacts(); this.notify.show('success', 'Impact créé'); },
      error: (e) => this.notify.show('error', 'Erreur création impact: ' + (e.error?.error || e.message))
    });
  }

  suggestImpactLevel() {
    const name = (this.impactForm.value.name || '').trim();
    if (!name) {
      this.notify.show('error', 'Entrez d\'abord le nom de l\'impact');
      return;
    }
    this.impactSuggestion = null; // loading state could be represented
    this.http.post<any>(`${this.backend}/ai/classify-impact`, { name }).subscribe({
      next: (d) => {
        if (d && d.niveau) {
          this.impactSuggestion = { niveau: d.niveau, confidence: d.confidence, source: d.source };
        } else {
          this.notify.show('error', 'Aucune suggestion reçue de l\'IA');
        }
      },
      error: (e) => {
        this.notify.show('error', 'Erreur suggestion IA: ' + (e.error?.error || e.message));
      }
    });
  }

  acceptSuggestion() {
    if (!this.impactSuggestion) return;
    this.impactForm.patchValue({ niveauImpact: this.impactSuggestion.niveau });
    this.impactSuggestion = null;
  }

  // Semantic search: ask backend to translate question -> SPARQL and run it
  askImpact() {
    const q = (this.semanticQuestion || '').trim();
    if (!q) {
      this.notify.show('error', 'Entrez une question pour la recherche sémantique.');
      return;
    }
    this.semanticLoading = true;
    this.semanticSparql = null;
    this.semanticResponse = null;

    this.http.post<any>(`${this.backend}/ask/impact`, { question: q }).subscribe({
      next: (d) => {
        // backend returns { sparql: '...', response: <fuseki json> }
        this.semanticSparql = d?.sparql || d?.SPARQL || null;
        this.semanticResponse = d?.response || d?.results || d || null;
        this.semanticLoading = false;
      },
      error: (e) => {
        this.semanticLoading = false;
        this.notify.show('error', 'Erreur recherche sémantique: ' + (e.error?.error || e.message));
      }
    });
  }

  clearSemantic() {
    this.semanticQuestion = '';
    this.semanticSparql = null;
    this.semanticResponse = null;
    this.semanticLoading = false;
  }

  // Semantic: Environnement
  askEnvironnement() {
    const q = (this.envSemanticQuestion || '').trim();
    if (!q) {
      this.notify.show('error', 'Entrez une question pour la recherche sémantique (Environnement).');
      return;
    }
    this.envSemanticLoading = true;
    this.envSemanticSparql = null;
    this.envSemanticResponse = null;

    this.http.post<any>(`${this.backend}/ask/environnement`, { question: q }).subscribe({
      next: (d) => {
        this.envSemanticSparql = d?.SPARQL || d?.sparql || null;
        this.envSemanticResponse = d?.response || d?.results || d || null;
        // if backend returned a short human answer, surface it in response for display
        if (d?.answer) {
          this.envSemanticResponse = { answer: d.answer, raw: this.envSemanticResponse };
        }
        this.envSemanticLoading = false;
      },
      error: (e) => {
        this.envSemanticLoading = false;
        this.notify.show('error', 'Erreur recherche sémantique (Environnement): ' + (e.error?.error || e.message));
      }
    });
  }

  clearEnvSemantic() {
    this.envSemanticQuestion = '';
    this.envSemanticSparql = null;
    this.envSemanticResponse = null;
    this.envSemanticLoading = false;
  }

  startEditImpact(impact: any) {
    this.editingImpact = { name: impact.name, niveauImpact: impact.niveauImpact || '' };
  }

  cancelEditImpact() {
    this.editingImpact = null;
  }

  saveImpactEdit() {
    if (!this.editingImpact) return;
    const name = this.editingImpact.name;
    const body: any = { niveauImpact: this.editingImpact.niveauImpact };
    this.http.put<any>(`${this.backend}/impact/${name}`, body).subscribe({
      next: () => { this.editingImpact = null; this.loadImpacts(); this.notify.show('success', 'Impact mis à jour'); },
      error: (e) => this.notify.show('error', 'Erreur mise à jour impact: ' + (e.error?.error || e.message))
    });
  }
}
