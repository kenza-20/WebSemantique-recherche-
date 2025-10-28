import { Routes } from '@angular/router';
import { QuestionFormPatient } from './question-form-patient/question-form-patient';
import { AdminComponent } from './admin/admin';
import { MedicamentSearchComponent } from './medicament-search/medicament-search';
import { SymptomeSearchComponent } from './symptome-search/symptome-search';
import { OrganeSearchComponent } from './organe-search/organe-search.component';
import { EffetSecondaireSearchComponent } from './effet-secondaire-search/effet-secondaire-search.component';
import { MedecinSearchComponent } from './medecin-search/medecin-search.component';
import { ConsultationSearchComponent } from './consultation-search/consultation-search.component';
import { ConsultationQueryComponent } from './consultation-search/consultation-query.component';
import { OrganeQueryComponent } from './organe-search/organe-query.component';
import { EffetSecondaireQueryComponent } from './effet-secondaire-search/effet-secondaire-query.component';
import { QuestionFormExam } from './question-form-exam/question-form-exam';

export const routes: Routes = [
  {
    path: '',
    redirectTo: 'medicaments',
    pathMatch: 'full'
  },
  {
    path: 'questionPatient',
    component: QuestionFormPatient
  },
  {
    path: 'admin',
    component: AdminComponent
  },
  {
    path: 'medicaments',
    component: MedicamentSearchComponent
  },
  {
    path: 'symptomes',
    component: SymptomeSearchComponent
  },
  {
    path: 'medecins',
    component: MedecinSearchComponent
  },
  {
    path: 'consultations',
    component: ConsultationSearchComponent
  },
  {
    path: 'consultation-query',
    component: ConsultationQueryComponent
  },
  {
    path: 'organes',
    component: OrganeSearchComponent
  },
  {
    path: 'organe-query',
    component: OrganeQueryComponent
  },
  {
    path: 'effets-secondaires',
    component: EffetSecondaireSearchComponent
  },
  {
    path: 'effet-secondaire-query',
    component: EffetSecondaireQueryComponent
  },
      {
    path: 'questionExamen',
    component: QuestionFormExam
  }
];
