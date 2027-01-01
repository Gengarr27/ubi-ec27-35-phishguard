import {
  Component,
  inject,
  signal,
} from '@angular/core';

import {
  RouterLink,
  RouterLinkActive,
} from '@angular/router';

import { AuthService } from '../services/auth.service';

@Component({
  selector: 'app-sidebar',
  standalone: true,

  imports: [
    RouterLink,
    RouterLinkActive,
  ],

  templateUrl: './sidebar.html',
  styleUrl: './sidebar.scss',
})
export class Sidebar {
  readonly auth = inject(AuthService);

  readonly menuOpen = signal(false);

  private readonly commonNavigation = [
    {
      label: 'Dashboard',
      path: '/dashboard',
    },
    {
      label: 'Triage Queue',
      path: '/queue',
    },
    {
      label: 'Campaigns',
      path: '/campaigns',
    },
    {
      label: 'Data Quality',
      path: '/monitoring',
    },
    {
      label: 'AI Assistant',
      path: '/rag',
    },
  ];

  private readonly leadNavigation = [
    ...this.commonNavigation,
    {
      label: 'Action Approvals',
      path: '/approvals',
    },
  ];

  get navigation() {
    return this.auth.isSocLead()
      ? this.leadNavigation
      : this.commonNavigation;
  }

  toggleMenu(): void {
    this.menuOpen.update((value) => !value);
  }

  closeMenu(): void {
    this.menuOpen.set(false);
  }

  logout(): void {
    this.auth.logout();
  }
}