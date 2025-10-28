// question-form-patient.ts
import { Component } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-question-form-patient',
  imports: [CommonModule],
  templateUrl: './question-form-patient.html',
  styleUrls: ['./question-form-patient.css']
})
export class QuestionFormPatient {
  question: string = '';
  response: any = null;      // Réponse brute de l'API
  loading: boolean = false;
  error: string | null = null;

  constructor(private http: HttpClient) {}

  onSubmit(event: Event) {
    event.preventDefault();
    if (!this.question.trim()) return;

    this.loading = true;
    this.error = null;
    this.response = null;

    const body = { question: this.question };

    this.http.post<any>('http://localhost:5000/ask', body)
      .subscribe({
        next: (data) => {
          this.response = data.response; // On ne garde que "response" pour l'affichage
          this.loading = false;
        },
        error: (err) => {
          this.error = err.error?.error || 'Erreur de connexion à l’API';
          this.loading = false;
        }
      });
  }

  getPatientKeys(): string[] {
    return this.response ? Object.keys(this.response) : [];
  }

  getProps(patient: string): { key: string, value: any }[] {
    const props = this.response[patient];
    if (!props) return [];
    return Object.entries(props).map(([key, value]) => ({ key, value }));
  }
}
