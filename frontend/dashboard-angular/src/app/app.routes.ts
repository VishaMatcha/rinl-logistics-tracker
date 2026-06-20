import { Routes } from '@angular/router';
import { authGuard } from './core/guards/auth.guard';

export const routes: Routes = [
  { path: '', redirectTo: 'login', pathMatch: 'full' },
  {
    path: 'login',
    loadComponent: () => import('./features/login/login.component').then((m) => m.LoginComponent),
  },
  {
    path: 'dashboard',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./features/dashboard/dashboard-shell.component').then((m) => m.DashboardShellComponent),
    children: [
      { path: '', redirectTo: 'live-map', pathMatch: 'full' },
      {
        path: 'live-map',
        loadComponent: () =>
          import('./features/live-map/live-map.component').then((m) => m.LiveMapComponent),
      },
      {
        path: 'shipments',
        loadComponent: () =>
          import('./features/shipments/shipments.component').then((m) => m.ShipmentsComponent),
      },
      {
        path: 'analytics',
        loadComponent: () =>
          import('./features/analytics/analytics.component').then((m) => m.AnalyticsComponent),
      },
    ],
  },
  { path: '**', redirectTo: 'login' },
];
