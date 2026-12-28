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
  CampaignListResponse,
  CampaignService,
} from '../../services/campaign.service';

import { Sidebar } from '../../shared/sidebar';

@Component({
  selector: 'app-campaigns',
  standalone: true,

  imports: [
    Sidebar,
    FormsModule,
    RouterLink,
    DatePipe,
    DecimalPipe,
    TitleCasePipe,
    MatButtonModule,
    MatProgressSpinnerModule,
  ],

  templateUrl: './campaigns.html',
  styleUrl: './campaigns.scss',
})
export class Campaigns implements OnInit, OnDestroy {
  private readonly service = inject(CampaignService);

  private request?: Subscription;

  readonly result = signal<CampaignListResponse | null>(null);
  readonly loading = signal(false);
  readonly error = signal('');

  search = '';
  page = 1;
  pageSize = 10;

  private appliedSearch = '';

  ngOnInit(): void {
    this.loadCampaigns();
  }

  loadCampaigns(): void {
    this.request?.unsubscribe();

    this.loading.set(true);
    this.error.set('');

    this.request = this.service
      .getCampaigns(
        this.page,
        this.pageSize,
        this.appliedSearch,
      )
      .subscribe({
        next: (data) => {
          this.result.set(data);
          this.loading.set(false);
        },

        error: () => {
          this.loading.set(false);

          this.error.set(
            'Unable to load campaigns. Please try again.',
          );
        },
      });
  }

  applySearch(): void {
    this.appliedSearch = this.search.trim();
    this.page = 1;

    this.loadCampaigns();
  }

  resetSearch(): void {
    this.search = '';
    this.appliedSearch = '';
    this.page = 1;

    this.loadCampaigns();
  }

  previousPage(): void {
    if (this.page > 1) {
      this.page--;

      this.loadCampaigns();
    }
  }

  nextPage(): void {
    const data = this.result();

    if (data && this.page < data.total_pages) {
      this.page++;

      this.loadCampaigns();
    }
  }

  ngOnDestroy(): void {
    this.request?.unsubscribe();
  }
}