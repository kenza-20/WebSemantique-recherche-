import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { NotificationService } from '../services/notification.service';

@Component({
  selector: 'app-admin',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  templateUrl: './admin.html',
  styleUrls: ['./admin.css']
})
export class AdminComponent implements OnInit {
  backend = 'http://localhost:5000';
  health: { status: string, triples?: number, detail?: string } | null = null;
  maladies: Array<any> = [];
  traitements: Array<any> = [];
  treatmentQuestion: string = '';
loadingTreatment: boolean = false;
treatmentResponse: any = null;
treatmentError: string = '';
  // cache for generated descriptions keyed by maladie name
  descriptions: { [name: string]: string | null } = {};

  // Reactive forms
  maladieForm!: FormGroup;
  traitementForm!: FormGroup;

  // UI state
  // notifications are handled by NotificationService

  // pending deletion confirmation (instead of confirm())
  pendingDelete: { type: 'maladie' | 'traitement'; name: string } | null = null;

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

    this.checkHealth();
    this.loadMaladies();
    this.loadTraitements();
  }

  // use NotificationService

  checkHealth() {
    this.http.get<any>(`${this.backend}/health`).subscribe({
      next: (d) => this.health = d,
      error: (e) => this.health = { status: 'unavailable', detail: e.error?.detail || e.message }
    });
  }

  loadMaladies() {
    this.http.get<any[]>(`${this.backend}/maladies`).subscribe({
      next: (d) => this.maladies = d,
  error: (e) => { console.warn('maladies load error', e); this.notify.show('error', 'Impossible de charger les maladies'); }
    });
  }

  createMaladie() {
    if (this.maladieForm.invalid) {
      this.notify.show('error', 'Formulaire invalide. Vérifiez les champs.');
      return;
    }
    const name = this.maladieForm.value.name.trim();
    // duplicate check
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

  describeMaladie(name: string) {
    // avoid duplicate calls
    if (this.descriptions[name]) return;
    this.descriptions[name] = null; // loading state
    this.http.post<any>(`${this.backend}/ai/describe-maladie`, { maladie: name }).subscribe({
      next: (d) => {
        this.descriptions[name] = d.description || 'Aucune description reçue.';
      },
      error: (e) => {
        this.descriptions[name] = `Erreur: ${(e.error?.error || e.message)}`;
        this.notify.show('error', 'Impossible de générer la description');
      }
    });
  }

  requestDelete(type: 'maladie' | 'traitement', name: string) {
    this.pendingDelete = { type, name };
  }

  cancelDelete() {
    this.pendingDelete = null;
  }

  confirmDelete() {
    if (!this.pendingDelete) return;
    const { type, name } = this.pendingDelete;
    this.pendingDelete = null;
    const url = type === 'maladie' ? `${this.backend}/maladie/${name}` : `${this.backend}/traitement/${name}`;
    this.http.delete<any>(url).subscribe({
      next: () => {
        if (type === 'maladie') this.loadMaladies(); else this.loadTraitements();
        this.notify.show('success', `${type === 'maladie' ? 'Maladie' : 'Traitement'} '${name}' supprimé(e)`);
      },
      error: (e) => this.notify.show('error', 'Erreur suppression: ' + (e.error?.error || e.message))
    });
  }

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


askTraitementAI(question: string) {
  if (!question.trim()) return;
  // optionnel: loader UI
  this.http.post<any>(`${this.backend}/ask_traitement`, { question }).subscribe({
    next: (res) => {
      console.log("Réponse AI Traitement:", res);
      // tu peux mettre à jour un tableau ou afficher dans l'UI
      this.notify.show('success', 'Réponse Traitement reçue');
    },
    error: (e) => {
      console.error("Erreur AI Traitement:", e);
      this.notify.show('error', 'Erreur lors de la génération de la requête Traitement');
    }
  });
}

// Méthodes utiles pour le template
getTreatmentKeys() {
  return this.treatmentResponse ? Object.keys(this.treatmentResponse) : [];
}
getTreatmentProps(key: string) {
  return this.treatmentResponse[key] || [];
}

// Méthode submit
onSubmitTraitement(event: Event) {
  event.preventDefault();
  if (!this.treatmentQuestion.trim()) return;

  this.loadingTreatment = true;
  this.treatmentResponse = null;
  this.treatmentError = '';

  this.http.post<any>(`${this.backend}/ask_traitement`, { question: this.treatmentQuestion })
    .subscribe({
      next: res => {
        // Vérifier si la réponse contient des bindings
        if (res.results?.bindings?.length) {
          const binding = res.results.bindings[0]; // prendre le premier résultat
          // Transformer la réponse pour correspondre au format attendu par le template
          this.treatmentResponse = {
            Antihypertenseur: Object.keys(binding).map(key => ({
              key,
              value: binding[key].value
            }))
          };
        } else {
          this.treatmentResponse = {};
        }
        this.loadingTreatment = false;
      },
      error: err => {
        this.treatmentError = err.error?.error || err.message;
        this.loadingTreatment = false;
      }
    });
}

  // AI suggestion functionality removed per request
}
