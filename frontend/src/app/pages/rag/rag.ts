import {
  Component,
  OnDestroy,
  inject,
  signal,
} from '@angular/core';

import { DecimalPipe } from '@angular/common';
import { FormsModule } from '@angular/forms';

import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';

import { Subscription } from 'rxjs';

import {
  RagService,
  RAGResponse,
} from '../../services/rag.service';

import { Sidebar } from '../../shared/sidebar';

@Component({
  selector: 'app-rag',
  standalone: true,

  imports: [
    Sidebar,
    FormsModule,
    DecimalPipe,
    MatButtonModule,
    MatProgressSpinnerModule,
  ],

  templateUrl: './rag.html',
  styleUrl: './rag.scss',
})
export class Rag implements OnDestroy {
  private readonly service = inject(RagService);

  private request?: Subscription;

  readonly messages = signal<RAGResponse[]>([]);

  readonly loading = signal(false);
  readonly error = signal('');

  readonly pendingQuestion = signal('');

  question = '';

  readonly suggestions = [
    'Who can approve containment actions?',
    'How should suspicious attachments be handled?',
    'What is the critical incident review time?',
    'When is a domain considered recently registered?',
  ];

  ask(): void {
    const text = this.question.trim();

    if (
      text.length < 3 ||
      text.length > 500 ||
      this.loading()
    ) {
      return;
    }

    this.error.set('');
    this.loading.set(true);
    this.pendingQuestion.set(text);

    this.question = '';

    this.request = this.service.ask(text).subscribe({
      next: (response) => {
        this.messages.update(
          (items) => [...items, response],
        );

        this.pendingQuestion.set('');
        this.loading.set(false);
      },

      error: (error) => {
        this.question = text;
        this.loading.set(false);
        this.pendingQuestion.set('');

        if (error.status === 503) {
          this.error.set(
            'The local AI service is unavailable. Check Ollama.',
          );
        } else if (
          error.status === 504 ||
          error.name === 'TimeoutError'
        ) {
          this.error.set(
            'The AI request timed out. Please try again.',
          );
        } else {
          this.error.set(
            'Unable to generate an answer. Please try again.',
          );
        }
      },
    });
  }

  selectSuggestion(question: string): void {
    this.question = question;
    this.ask();
  }

  clearChat(): void {
    this.request?.unsubscribe();

    this.messages.set([]);
    this.loading.set(false);
    this.pendingQuestion.set('');
    this.error.set('');

    this.question = '';
  }

  ngOnDestroy(): void {
    this.request?.unsubscribe();
  }
}