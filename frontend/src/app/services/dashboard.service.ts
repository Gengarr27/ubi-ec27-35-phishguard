import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';

export interface DashboardSummary {
  total_reports: number;
  phishing_reports: number;
  spam_reports: number;
  benign_reports: number;
  total_campaigns: number;
  total_indicators: number;
  blocklisted_indicators: number;
  affected_reports: number;
  pending_actions: number;

  severity_distribution: Record<string, number>;
  status_distribution: Record<string, number>;
  verdict_distribution: Record<string, number>;
}

@Injectable({
  providedIn: 'root'
})
export class DashboardService {

  private readonly http = inject(HttpClient);

  getSummary(): Observable<DashboardSummary> {
    return this.http.get<DashboardSummary>(
      `${environment.apiUrl}/dashboard/summary`
    );
  }
}