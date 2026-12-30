import {
  Component,
  Input,
  OnChanges,
  OnDestroy,
  inject,
  signal,
} from '@angular/core';

import {
  DatePipe,
  DecimalPipe,
  JsonPipe,
  TitleCasePipe,
} from '@angular/common';

import { HttpErrorResponse } from '@angular/common/http';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';

import { Subscription, TimeoutError } from 'rxjs';

import {
  AgentResponse,
  AgentService,
} from '../../services/agent.service';

@Component({
  selector: 'app-response-agent',
  standalone: true,

  imports: [
    DatePipe,
    DecimalPipe,
    JsonPipe,
    TitleCasePipe,
    MatButtonModule,
    MatProgressSpinnerModule,
  ],

  templateUrl: './response-agent.html',
  styleUrl: './response-agent.scss',
})
export class ResponseAgent implements OnChanges, OnDestroy {
  @Input({ required: true }) reportId!: number;

  @Input() reportStatus = '';

  private readonly agentService = inject(AgentService);

  readonly loading = signal(false);
  readonly result = signal<AgentResponse | null>(null);
  readonly error = signal('');

  private request?: Subscription;

  ngOnChanges(): void {
    this.request?.unsubscribe();

    this.result.set(null);
    this.loading.set(false);
    this.error.set('');
  }

  get isClosed(): boolean {
    return ['closed', 'resolved'].includes(
      this.reportStatus.toLowerCase(),
    );
  }

  runAgent(): void {
    if (this.loading() || this.isClosed) {
      return;
    }

    if (
      !Number.isSafeInteger(this.reportId) ||
      this.reportId <= 0
    ) {
      this.error.set('Invalid report identifier.');
      return;
    }

    this.loading.set(true);
    this.error.set('');
    this.result.set(null);

    this.request = this.agentService
      .proposeActions(this.reportId)
      .subscribe({
        next: (response) => {
          this.result.set(response);
          this.loading.set(false);
        },

        error: (error: unknown) => {
          this.loading.set(false);

          if (error instanceof TimeoutError) {
            this.error.set(
              'The investigation timed out. Check existing proposals before retrying.',
            );

            return;
          }

          if (error instanceof HttpErrorResponse) {
            switch (error.status) {
              case 401:
                this.error.set(
                  'Your session has expired. Please sign in again.',
                );
                break;

              case 403:
                this.error.set(
                  'You do not have permission to run this agent.',
                );
                break;

              case 404:
                this.error.set('Email report not found.');
                break;

              case 409:
                this.error.set(
                  'The report or supporting evidence has changed. Refresh the page.',
                );
                break;

              case 422:
                this.error.set(
                  'The investigation evidence could not be validated.',
                );
                break;

              case 503:
                this.error.set(
                  'The response agent is unavailable. Check Ollama and the knowledge base.',
                );
                break;

              default:
                this.error.set(
                  'Unable to complete the investigation. Check the backend connection.',
                );
            }

            return;
          }

          this.error.set('An unexpected error occurred.');
        },
      });
  }

  toolLabel(tool: string): string {
    const labels: Record<string, string> = {
      get_report: 'Retrieve email report',
      lookup_indicator: 'Check threat intelligence',
      find_campaign: 'Identify related campaigns',
      search_playbook: 'Retrieve security playbook',
    };

    return labels[tool] ?? tool;
  }

  actionLabel(action: string): string {
    const labels: Record<string, string> = {
      block: 'Block indicator',
      purge: 'Purge email',
      notify: 'Notify employee',
    };

    return labels[action] ?? action;
  }

  ngOnDestroy(): void {
    this.request?.unsubscribe();
  }
}