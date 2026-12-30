import {
  Component,
  OnDestroy,
  OnInit,
  inject,
  signal,
} from '@angular/core';

import {
  DatePipe,
  KeyValuePipe,
  TitleCasePipe,
} from '@angular/common';

import { ActivatedRoute, RouterLink } from '@angular/router';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';

import { Subscription } from 'rxjs';

import {
  InvestigationService,
  ReportDetail,
} from '../../services/investigation.service';

import { Sidebar } from '../../shared/sidebar';
import { ResponseAgent } from '../response-agent/response-agent';

@Component({
  selector: 'app-investigation',
  standalone: true,

  imports: [
    DatePipe,
    KeyValuePipe,
    TitleCasePipe,
    RouterLink,
    MatButtonModule,
    MatProgressSpinnerModule,
    Sidebar,
    ResponseAgent,
  ],

  templateUrl: './investigation.html',
  styleUrl: './investigation.scss',
})
export class Investigation implements OnInit, OnDestroy {
  private readonly route = inject(ActivatedRoute);

  private readonly investigationService = inject(
    InvestigationService,
  );

  readonly report = signal<ReportDetail | null>(null);
  readonly loading = signal(true);
  readonly error = signal('');

  private request?: Subscription;
  private routeSubscription?: Subscription;

  ngOnInit(): void {
    this.routeSubscription = this.route.paramMap.subscribe(
      (params) => {
        const reportId = Number(params.get('id'));

        this.loadReport(reportId);
      },
    );
  }

  loadReport(reportId: number): void {
    this.request?.unsubscribe();

    this.report.set(null);
    this.error.set('');

    if (!Number.isSafeInteger(reportId) || reportId <= 0) {
      this.loading.set(false);
      this.error.set('Invalid report ID.');
      return;
    }

    this.loading.set(true);

    this.request = this.investigationService
      .getReport(reportId)
      .subscribe({
        next: (data) => {
          this.report.set(data);
          this.loading.set(false);
        },

        error: (error) => {
          this.loading.set(false);

          if (error.status === 404) {
            this.error.set('Email report not found.');
          } else {
            this.error.set(
              'Unable to load investigation details.',
            );
          }
        },
      });
  }

  retry(): void {
    const reportId = Number(
      this.route.snapshot.paramMap.get('id'),
    );

    this.loadReport(reportId);
  }

  ngOnDestroy(): void {
    this.request?.unsubscribe();
    this.routeSubscription?.unsubscribe();
  }
}