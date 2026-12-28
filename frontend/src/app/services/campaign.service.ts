import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';
import { QueueItem } from './soc.service';

export interface CampaignSummary {
  id: number;
  campaign_id: string;
  sender_domain: string;
  subject_pattern: string;
  first_seen: string;
  last_seen: string;
  report_count: number;
  status: string;
}

export interface CampaignListResponse {
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  items: CampaignSummary[];
}

export interface CampaignDetail extends CampaignSummary {
  reports: QueueItem[];
}

@Injectable({
  providedIn: 'root',
})
export class CampaignService {
  private readonly http = inject(HttpClient);

  private readonly apiUrl = environment.apiUrl;

  getCampaigns(
    page = 1,
    pageSize = 10,
    search = '',
  ): Observable<CampaignListResponse> {
    let params = new HttpParams()
      .set('page', page)
      .set('page_size', pageSize);

    if (search.trim()) {
      params = params.set('search', search.trim());
    }

    return this.http.get<CampaignListResponse>(
      `${this.apiUrl}/campaigns`,
      { params },
    );
  }

  getCampaign(
    campaignId: string,
  ): Observable<CampaignDetail> {
    return this.http.get<CampaignDetail>(
      `${this.apiUrl}/campaigns/${encodeURIComponent(campaignId)}`,
    );
  }
}