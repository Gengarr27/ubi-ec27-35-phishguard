import {
  Component,
  OnDestroy,
  OnInit,
  inject,
  signal,
} from '@angular/core';

import {
  DatePipe,
  TitleCasePipe,
} from '@angular/common';

import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';

import { MatButtonModule } from '@angular/material/button';

import {
  MatProgressSpinnerModule,
} from '@angular/material/progress-spinner';

import { Subscription } from 'rxjs';

import { Sidebar } from '../../shared/sidebar';

import {
  ApprovalListResponse,
  ApprovalService,
  ApprovalStatus,
} from '../../services/approval.service';

import {
  ContainmentAction,
} from '../../services/agent.service';

@Component({
  selector: 'app-approvals',
  standalone: true,

  imports: [
    Sidebar,
    DatePipe,
    TitleCasePipe,
    FormsModule,
    RouterLink,
    MatButtonModule,
    MatProgressSpinnerModule,
  ],

  templateUrl: './approvals.html',
  styleUrl: './approvals.scss',
})
export class Approvals implements OnInit, OnDestroy {
  private readonly approvalService = inject(
    ApprovalService,
  );

  readonly loading = signal(false);
  readonly error = signal('');
  readonly success = signal('');

  readonly selectedStatus =
    signal<ApprovalStatus>('pending');

  readonly data =
    signal<ApprovalListResponse | null>(null);

  readonly processingId = signal<number | null>(null);

  readonly page = signal(1);

  readonly statuses: ApprovalStatus[] = [
    'pending',
    'approved',
    'rejected',
  ];

  readonly comments: Record<number, string> = {};

  private listRequest?: Subscription;
  private reviewRequest?: Subscription;

  ngOnInit(): void {
    this.loadActions();
  }

  loadActions(): void {
    this.listRequest?.unsubscribe();

    this.loading.set(true);
    this.error.set('');
    this.data.set(null);

    this.listRequest = this.approvalService
      .getActions(
        this.selectedStatus(),
        this.page(),
        10,
      )
      .subscribe({
        next: (response) => {
          if (
            response.items.length === 0 &&
            this.page() > 1
          ) {
            this.page.update((value) => value - 1);
            this.loadActions();
            return;
          }

          this.data.set(response);
          this.loading.set(false);
        },

        error: (error) => {
          this.loading.set(false);

          if (error.status === 403) {
            this.error.set(
              'SOC lead permission is required.',
            );
          } else {
            this.error.set(
              'Unable to load containment actions.',
            );
          }
        },
      });
  }

  changeStatus(status: ApprovalStatus): void {
    if (this.processingId() !== null) {
      return;
    }

    this.selectedStatus.set(status);
    this.page.set(1);
    this.success.set('');

    this.loadActions();
  }

  changePage(page: number): void {
    const totalPages = this.data()?.total_pages ?? 0;

    if (
      page < 1 ||
      page > totalPages ||
      this.processingId() !== null
    ) {
      return;
    }

    this.page.set(page);
    this.success.set('');

    this.loadActions();
  }

  review(
    action: ContainmentAction,
    decision: 'approve' | 'reject',
  ): void {
    if (
      this.processingId() !== null ||
      action.status !== 'pending'
    ) {
      return;
    }

    const confirmed = window.confirm(
      `Confirm ${decision} for simulated action #${action.id}?\n\n` +
      `Action: ${action.action_type}\n` +
      `Target: ${action.target}\n\n` +
      'This decision will be recorded in the audit log.',
    );

    if (!confirmed) {
      return;
    }

    this.processingId.set(action.id);
    this.error.set('');
    this.success.set('');

    const comment = this.comments[action.id] ?? '';

    const request =
      decision === 'approve'
        ? this.approvalService.approveAction(
            action.id,
            comment,
          )
        : this.approvalService.rejectAction(
            action.id,
            comment,
          );

    this.reviewRequest = request.subscribe({
      next: (response) => {
        let message = response.message;

        if (response.campaign_status) {
          message +=
            ` Campaign status: ${response.campaign_status}.`;
        }

        this.success.set(message);

        delete this.comments[action.id];

        this.processingId.set(null);

        this.loadActions();
      },

      error: (error) => {
        this.processingId.set(null);

        switch (error.status) {
          case 403:
            this.error.set(
              'SOC lead permission is required.',
            );
            break;

          case 404:
            this.error.set(
              'The selected action no longer exists.',
            );
            break;

          case 409:
            this.error.set(
              'This action cannot be reviewed. Refresh the list.',
            );
            break;

          case 422:
            this.error.set(
              'Please check your review comment.',
            );
            break;

          default:
            this.error.set(
              'Unable to confirm the decision. Refresh before retrying.',
            );
        }
      },
    });
  }

  actionLabel(type: string): string {
    const labels: Record<string, string> = {
      block: 'Block indicator',
      purge: 'Purge email',
      notify: 'Notify employee',
    };

    return labels[type] ?? type;
  }

  ngOnDestroy(): void {
    this.listRequest?.unsubscribe();
    this.reviewRequest?.unsubscribe();
  }
}