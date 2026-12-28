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

import {
  ActivatedRoute,
  RouterLink,
} from '@angular/router';

import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';

import { Subscription } from 'rxjs';

import {
  CampaignDetail,
  CampaignService,
} from '../../services/campaign.service';

import { Sidebar } from '../../shared/sidebar';

@Component({
  selector: 'app-campaign-detail',
  standalone: true,

  imports: [
    Sidebar,
    RouterLink,
    DatePipe,
    DecimalPipe,
    TitleCasePipe,
    MatButtonModule,
    MatProgressSpinnerModule,
  ],

  templateUrl: './campaign-detail.html',
  styleUrl: './campaign-detail.scss',
})
export class CampaignDetailComponent
  implements OnInit, OnDestroy
{
  private readonly route = inject(ActivatedRoute);
  private readonly service = inject(CampaignService);

  private request?: Subscription;
  private routeSubscription?: Subscription;

  readonly campaign = signal<CampaignDetail | null>(null);
  readonly loading = signal(true);
  readonly error = signal('');

  private campaignId = '';

  ngOnInit(): void {
    this.routeSubscription = this.route.paramMap.subscribe(
      (params) => {
        this.campaignId = params.get('campaignId') ?? '';

        this.loadCampaign();
      },
    );
  }

  loadCampaign(): void {
    this.request?.unsubscribe();

    this.campaign.set(null);
    this.error.set('');

    if (!this.campaignId) {
      this.loading.set(false);
      this.error.set('Invalid campaign ID.');
      return;
    }

    this.loading.set(true);

    this.request = this.service
      .getCampaign(this.campaignId)
      .subscribe({
        next: (data) => {
          this.campaign.set(data);
          this.loading.set(false);
        },

        error: (error) => {
          this.loading.set(false);

          this.error.set(
            error.status === 404
              ? 'Campaign not found.'
              : 'Unable to load campaign details.',
          );
        },
      });
  }

  ngOnDestroy(): void {
    this.request?.unsubscribe();
    this.routeSubscription?.unsubscribe();
  }
}