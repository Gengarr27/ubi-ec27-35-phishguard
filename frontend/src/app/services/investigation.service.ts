import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';

export interface IndicatorResponse {
  id: number;
  indicator_type: string;
  indicator_value: string;
  source: string;
  is_blocklisted: boolean;
  threat_category: string | null;
  severity: string | null;
  reputation_score: number | null;
  intel_source: string | null;
  domain_age_days: number | null;
  is_new_domain: boolean | null;
}

export interface VerdictResponse {
  risk_score: number;
  verdict: string;
  severity: string;
  blocklisted_types: string[];
  youngest_domain_days: number | null;
  promotional_subject: boolean;
  points: Record<string, number>;
}

export interface ReportDetail {
  id: number;
  message_id: string;
  sender: string;
  sender_domain: string;
  reply_to: string | null;
  reply_to_domain: string | null;
  subject: string;
  body: string;
  reported_by: string;
  reported_at: string;
  received_hosts: string[];
  urls: string[];
  url_domains: string[];
  attachment_hashes: string[];
  url_count: number;
  attachment_count: number;
  has_url: boolean;
  has_attachment: boolean;
  domain_mismatch: boolean;
  status: string;
  verdict: VerdictResponse | null;
  indicators: IndicatorResponse[];
  campaign_ids: string[];
}

@Injectable({
  providedIn: 'root',
})
export class InvestigationService {
  private readonly http = inject(HttpClient);

  private readonly apiUrl = environment.apiUrl;

  getReport(reportId: number): Observable<ReportDetail> {
    return this.http.get<ReportDetail>(
      `${this.apiUrl}/reports/${reportId}`,
    );
  }
}