import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';

export interface QualityResult {
  check_id: string;
  name: string;
  source: string;
  checked: number;
  failed: number;
  status: string;
  checked_at: string;
}

export interface PipelineStage {
  stage: string;
  module: string;
  status: string;
  duration_seconds: number;
  exit_code: number;
}

export interface PipelineRun {
  id: number;
  seed: number;
  target_layer: string;
  status: string;
  started_at: string;
  finished_at: string | null;
  duration_seconds: number | null;
  completed_stages: number;
  failed_stage: string | null;
  stages: PipelineStage[];
}

@Injectable({
  providedIn: 'root',
})
export class MonitoringService {
  private readonly http = inject(HttpClient);

  private readonly apiUrl = environment.apiUrl;

  getQualityResults(): Observable<QualityResult[]> {
    return this.http.get<QualityResult[]>(
      `${this.apiUrl}/quality/results`,
    );
  }

  getPipelineRuns(limit = 20): Observable<PipelineRun[]> {
    return this.http.get<PipelineRun[]>(
      `${this.apiUrl}/pipeline/runs`,
      {
        params: { limit },
      },
    );
  }
}