import { Routes } from '@angular/router';
import { QuestionFormPatient } from './question-form-patient/question-form-patient';
import { AdminComponent } from './admin/admin';

export const routes: Routes = [
    {
    path: '',
    redirectTo: 'questionPatient',
    pathMatch: 'full'
  },
  {
    path: 'questionPatient',
    component: QuestionFormPatient
  }
  ,{
    path: 'admin',
    component: AdminComponent
  }
];
