import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';

export interface QueueItem {
  id: number;
  message_id: string;
  sender: string;
  sender_domain: string;
  subject: string;
  reported_by: string;
  reported_at: string;
  status: string;
  risk_score: number;
  verdict: string;
  severity: string;
  url_count: number;
  attachment_count: number;
}

export interface QueueResponse {
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  items: QueueItem[];
}

export interface QueueFilters {
  page: number;
  page_size: number;
  search?: string;
  verdict?: string;
  severity?: string;
  status?: string;
  min_risk?: number | null;
  max_risk?: number | null;
  has_attachment?: string;
  has_url?: string;
  sort_by?: string;
  sort_order?: string;
}

@Injectable({
  providedIn: 'root',
})
export class SocService {
  private readonly http = inject(HttpClient);

  private readonly apiUrl = environment.apiUrl;

  getQueue(filters: QueueFilters): Observable<QueueResponse> {
    let params = new HttpParams();

    for (const [key, value] of Object.entries(filters)) {
      if (
        value !== null &&
        value !== undefined &&
        value !== ''
      ) {
        params = params.set(key, String(value));
      }
    }

    return this.http.get<QueueResponse>(
      `${this.apiUrl}/queue`,
      { params },
    );
  }
}