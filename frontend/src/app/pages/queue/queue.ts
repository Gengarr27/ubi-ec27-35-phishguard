import {
  Component,
  OnDestroy,
  OnInit,
  inject,
  signal,
} from '@angular/core';

import {
  DatePipe,
  DecimalPipe,
  TitleCasePipe,
} from '@angular/common';

import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';

import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';

import { Subscription } from 'rxjs';

import {
  QueueFilters,
  QueueResponse,
  SocService,
} from '../../services/soc.service';

import { Sidebar } from '../../shared/sidebar';

@Component({
  selector: 'app-queue',
  standalone: true,

  imports: [
    FormsModule,
    RouterLink,
    DatePipe,
    DecimalPipe,
    TitleCasePipe,
    MatButtonModule,
    MatProgressSpinnerModule,
    Sidebar,
  ],

  templateUrl: './queue.html',
  styleUrl: './queue.scss',
})
export class Queue implements OnInit, OnDestroy {
  private readonly socService = inject(SocService);

  private request?: Subscription;

  readonly loading = signal(false);
  readonly error = signal('');
  readonly result = signal<QueueResponse | null>(null);

  filters: QueueFilters = this.defaultFilters();

  private defaultFilters(): QueueFilters {
    return {
      page: 1,
      page_size: 20,
      search: '',
      verdict: '',
      severity: '',
      status: '',
      min_risk: null,
      max_risk: null,
      has_attachment: '',
      has_url: '',
      sort_by: 'risk_score',
      sort_order: 'desc',
    };
  }

  ngOnInit(): void {
    this.loadQueue();
  }

  loadQueue(): void {
    this.request?.unsubscribe();

    this.error.set('');
    this.loading.set(false);

    const minRisk = this.filters.min_risk;
    const maxRisk = this.filters.max_risk;

    if (
      minRisk != null &&
      (minRisk < 0 || minRisk > 100)
    ) {
      this.error.set(
        'Minimum risk must be between 0 and 100.',
      );

      return;
    }

    if (
      maxRisk != null &&
      (maxRisk < 0 || maxRisk > 100)
    ) {
      this.error.set(
        'Maximum risk must be between 0 and 100.',
      );

      return;
    }

    if (
      minRisk != null &&
      maxRisk != null &&
      minRisk > maxRisk
    ) {
      this.error.set(
        'Minimum risk cannot exceed maximum risk.',
      );

      return;
    }

    this.loading.set(true);

    this.request = this.socService
      .getQueue({
        ...this.filters,
        search: this.filters.search?.trim(),
      })
      .subscribe({
        next: (data) => {
          this.result.set(data);
          this.loading.set(false);
        },

        error: (error) => {
          this.loading.set(false);
          this.result.set(null);

          if (error.status === 422) {
            this.error.set(
              'Invalid filter parameters. Check your selections.',
            );
          } else if (error.status === 403) {
            this.error.set(
              'You do not have permission to view reports.',
            );
          } else {
            this.error.set(
              'Unable to load reports. Please try again.',
            );
          }
        },
      });
  }

  applyFilters(): void {
    this.filters.page = 1;

    this.loadQueue();
  }

  resetFilters(): void {
    this.filters = this.defaultFilters();

    this.loadQueue();
  }

  previousPage(): void {
    if (this.filters.page > 1) {
      this.filters.page--;

      this.loadQueue();
    }
  }

  nextPage(): void {
    const data = this.result();

    if (data && data.page < data.total_pages) {
      this.filters.page++;

      this.loadQueue();
    }
  }

  changePageSize(): void {
    this.filters.page = 1;

    this.loadQueue();
  }

  sortBy(column: string): void {
    if (this.filters.sort_by === column) {
      this.filters.sort_order =
        this.filters.sort_order === 'asc'
          ? 'desc'
          : 'asc';
    } else {
      this.filters.sort_by = column;
      this.filters.sort_order = 'desc';
    }

    this.filters.page = 1;

    this.loadQueue();
  }

  sortIcon(column: string): string {
    if (this.filters.sort_by !== column) {
      return '↕';
    }

    return this.filters.sort_order === 'asc'
      ? '↑'
      : '↓';
  }

  ngOnDestroy(): void {
    this.request?.unsubscribe();
  }
}