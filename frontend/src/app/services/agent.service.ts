import { inject, Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, timeout } from 'rxjs';

import { environment } from '../../environments/environment';

export interface AgentCitation {
  chunk_id: string;
  document_name: string;
  section_title: string;
  excerpt: string;
  similarity: number | null;
  retrieval_method?: string;
}

export interface AgentToolTrace {
  tool: string;
  input: Record<string, unknown>;
  output: unknown;
  status: string;
  error?: string | null;
}

export interface AgentRecommendation {
  action_type: string;
  target: string;
  rationale: string;
  citations: AgentCitation[];
}

export interface ContainmentAction {
  id: number;
  report_id: number;
  campaign_id: number | null;
  proposed_by: number;
  reviewed_by: number | null;
  action_type: string;
  target: string;
  rationale: string;
  evidence: Record<string, unknown>;
  citations: AgentCitation[];
  status: string;
  is_simulated: boolean;
  review_comment: string | null;
  proposed_at: string;
  reviewed_at: string | null;
}

export interface AgentResponse {
  run_id: string;
  report_id: number;
  model: string;
  status: string;
  duration_seconds: number;
  tool_call_count: number;
  trace: AgentToolTrace[];
  recommendations: AgentRecommendation[];
  actions: ContainmentAction[];
  requires_approval: boolean;
  is_simulated: boolean;
}

@Injectable({
  providedIn: 'root',
})
export class AgentService {
  private readonly http = inject(HttpClient);

  private readonly apiUrl = environment.apiUrl;

  proposeActions(reportId: number): Observable<AgentResponse> {
    return this.http
      .post<AgentResponse>(
        `${this.apiUrl}/actions/${reportId}/propose`,
        {},
      )
      .pipe(timeout(120000));
  }
}