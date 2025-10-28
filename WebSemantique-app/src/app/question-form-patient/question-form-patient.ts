// question-form-patient.ts
import { Component } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-question-form-patient',
  imports: [CommonModule, FormsModule],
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
    console.log('🚀 onSubmit appelé !');
    console.log('📝 Question:', this.question);
    console.log('🔢 Question length:', this.question.length);
    console.log('✂️ Question trimmed:', this.question.trim());
    
    event.preventDefault();
    
    if (!this.question.trim()) {
      console.warn('⚠️ Question vide, arrêt');
      return;
    }

    console.log('✅ Validation OK, préparation requête HTTP...');
    
    this.loading = true;
    this.error = null;
    this.response = null;

    const body = { question: this.question };

    console.log('🔍 Envoi de la question:', this.question);
    console.log('📦 Body:', body);
    console.log('🌐 URL:', 'http://localhost:5000/ask');

    this.http.post<any>('http://localhost:5000/ask', body)
      .subscribe({
        next: (data) => {
          console.log('✅ Réponse complète reçue:', data);
          console.log('📊 Résultats:', data.results);
          this.response = data; // Stocke toute la réponse
          this.loading = false;
        },
        error: (err) => {
          console.error('❌ Erreur complète:', err);
          this.error = err.error?.error || 'Erreur de connexion à API';
          this.loading = false;
        }
      });
  }

  getPatientKeys(): string[] {
    if (!this.response || !this.response.results) return [];
    
    // Extraire les entités uniques des résultats
    const entities: Set<string> = new Set();
    
    this.response.results.forEach((result: any) => {
      // Si l'entité est spécifiée dans le résultat
      if (result.entity) {
        entities.add(result.entity);
      }
      // Sinon, essayer d'extraire des résultats individuels
      if (result.results && Array.isArray(result.results)) {
        result.results.forEach((item: any) => {
          // Chercher un nom de patient dans les propriétés
          const patientName = item.aNom || this.response.entities?.[0] || 'Patient';
          entities.add(patientName);
        });
      }
    });
    
    return Array.from(entities);
  }

  getProps(patient: string): { key: string, value: any }[] {
    if (!this.response || !this.response.results) return [];
    
    // Trouver le résultat correspondant au patient
    for (const result of this.response.results) {
      if (result.entity === patient || this.response.entities?.includes(patient)) {
        if (result.results && Array.isArray(result.results)) {
          // Si on a plusieurs lignes de résultats (par ex. plusieurs symptômes)
          // on agrège toutes les propriétés uniques
          const propsMap = new Map<string, Set<any>>();
          
          result.results.forEach((item: any) => {
            Object.entries(item).forEach(([key, value]) => {
              if (value !== null && value !== undefined && value !== '') {
                if (!propsMap.has(key)) {
                  propsMap.set(key, new Set());
                }
                propsMap.get(key)!.add(value);
              }
            });
          });
          
          // Convertir en tableau de {key, value}
          return Array.from(propsMap.entries()).map(([key, valueSet]) => {
            const values = Array.from(valueSet);
            return {
              key,
              value: values.length === 1 ? values[0] : values.join(', ')
            };
          });
        }
      }
    }
    
    return [];
  }
}
