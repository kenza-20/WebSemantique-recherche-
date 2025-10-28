import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';

/**
 * Service pour la recherche sémantique de médicaments et symptômes
 */
@Injectable({
  providedIn: 'root'
})
export class MedicalSearchService {
  private apiUrl = 'http://localhost:5000/api';

  constructor(private http: HttpClient) {}

  /**
   * Recherche sémantique générale (médicaments ou symptômes)
   */
  search(question: string): Observable<any> {
    return this.http.post(`${this.apiUrl}/search`, { question });
  }

  /**
   * Liste tous les médicaments
   */
  getAllMedicaments(): Observable<any> {
    return this.http.get(`${this.apiUrl}/medicaments`);
  }

  /**
   * Liste tous les symptômes
   */
  getAllSymptomes(): Observable<any> {
    return this.http.get(`${this.apiUrl}/symptomes`);
  }

  /**
   * Récupère les détails d'un médicament
   */
  getMedicamentDetails(nom: string): Observable<any> {
    return this.http.get(`${this.apiUrl}/medicament/${nom}`);
  }

  /**
   * Récupère les détails d'un symptôme
   */
  getSymptomeDetails(nom: string): Observable<any> {
    return this.http.get(`${this.apiUrl}/symptome/${nom}`);
  }

  /**
   * Recherche par maladie (médicaments et symptômes associés)
   */
  searchByMaladie(maladie: string): Observable<any> {
    return this.http.post(`${this.apiUrl}/search-by-maladie`, { maladie });
  }

  /**
   * Vérifie la santé de l'API
   */
  healthCheck(): Observable<any> {
    return this.http.get('http://localhost:5000/health');
  }
}
