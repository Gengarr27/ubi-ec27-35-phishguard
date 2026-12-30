import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, timeout } from 'rxjs';

import { environment } from '../../environments/environment';

export interface SourceCitation {
  chunk_id: string;
  document_name: string;
  section_title: string;
  similarity: number;
  excerpt: string;
}

export interface RAGResponse {
  question: string;
  answer: string;
  refused: boolean;
  model: string;
  citations: SourceCitation[];
}

@Injectable({
  providedIn: 'root',
})
export class RagService {
  private readonly http = inject(HttpClient);

  private readonly apiUrl = environment.apiUrl;

  ask(question: string): Observable<RAGResponse> {
    return this.http
      .post<RAGResponse>(
        `${this.apiUrl}/rag/ask`,
        { question },
      )
      .pipe(timeout(200000));
  }
}