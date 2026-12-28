import {
  Component,
  OnDestroy,
  OnInit,
  computed,
  inject,
  signal,
} from '@angular/core';

import {
  DatePipe,
  DecimalPipe,
  UpperCasePipe,
} from '@angular/common';

import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';

import { forkJoin, Subscription } from 'rxjs';

import {
  MonitoringService,
  PipelineRun,
  QualityResult,
} from '../../services/monitoring.service';

import { Sidebar } from '../../shared/sidebar';

@Component({
  selector: 'app-monitoring',
  standalone: true,

  imports: [
    Sidebar,
    DatePipe,
    DecimalPipe,
    UpperCasePipe,
    MatButtonModule,
    MatProgressSpinnerModule,
  ],

  templateUrl: './monitoring.html',
  styleUrl: './monitoring.scss',
})
export class Monitoring implements OnInit, OnDestroy {
  private readonly service = inject(MonitoringService);

  private request?: Subscription;

  readonly checks = signal<QualityResult[]>([]);
  readonly runs = signal<PipelineRun[]>([]);

  readonly loading = signal(true);
  readonly error = signal('');

  readonly passedChecks = computed(
    () => this.checks().filter(
      (check) => check.status === 'PASS',
    ).length,
  );

  readonly failedChecks = computed(
    () => this.checks().filter(
      (check) => check.status === 'FAIL',
    ).length,
  );

  readonly passRate = computed(() => {
    const total = this.checks().length;

    if (total === 0) {
      return 0;
    }

    return (this.passedChecks() / total) * 100;
  });

  readonly expandedRun = signal<number | null>(null);

  ngOnInit(): void {
    this.loadMonitoring();
  }

  loadMonitoring(): void {
    this.request?.unsubscribe();

    this.loading.set(true);
    this.error.set('');

    this.request = forkJoin({
      checks: this.service.getQualityResults(),
      runs: this.service.getPipelineRuns(),
    }).subscribe({
      next: ({ checks, runs }) => {
        this.checks.set(checks);
        this.runs.set(runs);

        this.expandedRun.set(runs[0]?.id ?? null);

        this.loading.set(false);
      },

      error: () => {
        this.loading.set(false);

        this.error.set(
          'Unable to load monitoring information.',
        );
      },
    });
  }

  toggleRun(id: number): void {
    this.expandedRun.update(
      (current) => current === id ? null : id,
    );
  }

  ngOnDestroy(): void {
    this.request?.unsubscribe();
  }
}