// question-form-exam.ts
import { Component } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-question-form-exam',
  imports: [CommonModule],
  templateUrl: './question-form-exam.html',
  styleUrls: ['./question-form-exam.css']
})
export class QuestionFormExam {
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

    // Changer l'URL pour la route /ask_exam
    this.http.post<any>('http://localhost:5000/ask_exam', body)
      .subscribe({
        next: (data) => {
          this.response = data.response; 
          this.loading = false;
        },
        error: (err) => {
          this.error = err.error?.error || 'Erreur de connexion à l’API';
          this.loading = false;
        }
      });
  }

  getExamKeys(): string[] {
    return this.response ? Object.keys(this.response) : [];
  }

  getProps(exam: string): { key: string, value: any }[] {
    const props = this.response[exam];
    if (!props) return [];
    return Object.entries(props).map(([key, value]) => ({ key, value }));
  }
}
