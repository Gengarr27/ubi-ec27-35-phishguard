import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';

import { ContainmentAction } from './agent.service';

export type ApprovalStatus =
  | 'pending'
  | 'approved'
  | 'rejected';

export interface ApprovalListResponse {
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  items: ContainmentAction[];
}

export interface ReviewResponse {
  message: string;
  action: ContainmentAction;
  campaign_status: string | null;
}

@Injectable({
  providedIn: 'root',
})
export class ApprovalService {
  private readonly http = inject(HttpClient);

  private readonly apiUrl = environment.apiUrl;

  getActions(
    status: ApprovalStatus,
    page = 1,
    pageSize = 10,
  ): Observable<ApprovalListResponse> {
    const params = new HttpParams()
      .set('status', status)
      .set('page', page)
      .set('page_size', pageSize);

    return this.http.get<ApprovalListResponse>(
      `${this.apiUrl}/actions`,
      { params },
    );
  }

  approveAction(
    actionId: number,
    comment: string,
  ): Observable<ReviewResponse> {
    return this.http.post<ReviewResponse>(
      `${this.apiUrl}/actions/${actionId}/approve`,
      {
        comment: comment.trim() || null,
      },
    );
  }

  rejectAction(
    actionId: number,
    comment: string,
  ): Observable<ReviewResponse> {
    return this.http.post<ReviewResponse>(
      `${this.apiUrl}/actions/${actionId}/reject`,
      {
        comment: comment.trim() || null,
      },
    );
  }
}