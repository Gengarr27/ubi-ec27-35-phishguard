import { Routes } from '@angular/router';

import {
  authGuard,
  socLeadGuard,
} from './core/auth.guard';

export const routes: Routes = [
  {
    path: '',
    redirectTo: 'dashboard',
    pathMatch: 'full',
  },

  {
    path: 'login',
    loadComponent: () =>
      import('./pages/login/login').then(
        (module) => module.Login,
      ),
  },

  {
    path: 'dashboard',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./pages/dashboard/dashboard').then(
        (module) => module.Dashboard,
      ),
  },

  {
    path: 'queue',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./pages/queue/queue').then(
        (module) => module.Queue,
      ),
  },

  {
    path: 'reports/:id',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./pages/investigation/investigation').then(
        (module) => module.Investigation,
      ),
  },

  {
    path: 'campaigns',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./pages/campaigns/campaigns').then(
        (module) => module.Campaigns,
      ),
  },

  {
    path: 'campaigns/:campaignId',
    canActivate: [authGuard],
    loadComponent: () =>
      import(
        './pages/campaign-detail/campaign-detail'
      ).then(
        (module) => module.CampaignDetailComponent,
      ),
  },

  {
    path: 'monitoring',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./pages/monitoring/monitoring').then(
        (module) => module.Monitoring,
      ),
  },

  {
    path: 'rag',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./pages/rag/rag').then(
        (module) => module.Rag,
      ),
  },

  {
    path: 'approvals',
    canActivate: [socLeadGuard],
    loadComponent: () =>
      import('./pages/approvals/approvals').then(
        (module) => module.Approvals,
      ),
  },

  {
    path: '**',
    redirectTo: 'dashboard',
  },
];