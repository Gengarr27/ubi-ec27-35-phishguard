import {
  Component,
  ElementRef,
  OnDestroy,
  OnInit,
  ViewChild,
  inject,
  signal
} from '@angular/core';

import { DecimalPipe } from '@angular/common';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';

import Chart from 'chart.js/auto';

import { AuthService } from '../../services/auth.service';

import {
  DashboardService,
  DashboardSummary
} from '../../services/dashboard.service';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [
    DecimalPipe,
    MatButtonModule,
    MatProgressSpinnerModule
  ],
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.scss'
})
export class Dashboard implements OnInit, OnDestroy {

  readonly auth = inject(AuthService);

  private readonly dashboardService =
    inject(DashboardService);

  readonly summary = signal<DashboardSummary | null>(null);

  readonly loading = signal(true);
  readonly error = signal('');

  @ViewChild('verdictChart')
  set verdictCanvas(
    element: ElementRef<HTMLCanvasElement> | undefined
  ) {
    this.verdictChart?.destroy();

    const data = this.summary();

    if (element && data) {
      this.createVerdictChart(
        element.nativeElement,
        data
      );
    }
  }

  @ViewChild('severityChart')
  set severityCanvas(
    element: ElementRef<HTMLCanvasElement> | undefined
  ) {
    this.severityChart?.destroy();

    const data = this.summary();

    if (element && data) {
      this.createSeverityChart(
        element.nativeElement,
        data
      );
    }
  }

  private verdictChart?: Chart;
  private severityChart?: Chart;

  ngOnInit(): void {
    this.loadDashboard();
  }

  loadDashboard(): void {

    this.loading.set(true);
    this.error.set('');

    this.dashboardService.getSummary().subscribe({
      next: data => {
        this.summary.set(data);
        this.loading.set(false);
      },

      error: () => {
        this.error.set(
          'Unable to retrieve dashboard statistics.'
        );

        this.loading.set(false);
      }
    });
  }

  private createVerdictChart(
    canvas: HTMLCanvasElement,
    data: DashboardSummary
  ): void {

    this.verdictChart = new Chart(canvas, {
      type: 'doughnut',

      data: {
        labels: ['Phishing', 'Spam', 'Benign'],

        datasets: [{
          data: [
            data.phishing_reports,
            data.spam_reports,
            data.benign_reports
          ],

          backgroundColor: [
            '#fb7185',
            '#fbbf24',
            '#34d399'
          ],

          borderColor: '#111c2e',
          borderWidth: 4
        }]
      },

      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '72%',

        plugins: {
          legend: {
            position: 'bottom',

            labels: {
              color: '#cbd5e1',
              padding: 22,
              usePointStyle: true
            }
          }
        }
      }
    });
  }

  private createSeverityChart(
    canvas: HTMLCanvasElement,
    data: DashboardSummary
  ): void {

    const severity = data.severity_distribution;

    this.severityChart = new Chart(canvas, {
      type: 'bar',

      data: {
        labels: [
          'Critical',
          'High',
          'Medium',
          'Low'
        ],

        datasets: [{
          label: 'Reports',

          data: [
            severity['critical'] ?? 0,
            severity['high'] ?? 0,
            severity['medium'] ?? 0,
            severity['low'] ?? 0
          ],

          backgroundColor: [
            '#fb7185',
            '#fb923c',
            '#fbbf24',
            '#60a5fa'
          ],

          borderRadius: 7,
          maxBarThickness: 65
        }]
      },

      options: {
        responsive: true,
        maintainAspectRatio: false,

        plugins: {
          legend: {
            display: false
          }
        },

        scales: {
          x: {
            ticks: {
              color: '#94a6bf'
            },

            grid: {
              display: false
            }
          },

          y: {
            beginAtZero: true,

            ticks: {
              color: '#94a6bf'
            },

            grid: {
              color: '#23334b'
            }
          }
        }
      }
    });
  }

  logout(): void {
    this.auth.logout();
  }

  ngOnDestroy(): void {
    this.verdictChart?.destroy();
    this.severityChart?.destroy();
  }
}