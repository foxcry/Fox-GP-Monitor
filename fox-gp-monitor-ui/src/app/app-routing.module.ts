import { Routes } from '@angular/router';

export const routes: Routes = [
  { path: '', redirectTo: '/vagas', pathMatch: 'full' },
  { path: 'vagas', loadComponent: () => import('./components/job-list/job-list.component').then(m => m.JobListComponent) },
  { path: 'vagas/:id', loadComponent: () => import('./components/job-detail/job-detail.component').then(m => m.JobDetailComponent) },
  { path: 'dashboard', loadComponent: () => import('./components/dashboard/dashboard.component').then(m => m.DashboardComponent) },
  { path: '**', redirectTo: '/vagas' }
];
