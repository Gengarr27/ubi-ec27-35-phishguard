import { DecimalPipe } from '@angular/common';
import {
  Component,
  ElementRef,
  OnDestroy,
  OnInit,
  ViewChild,
  inject,
  signal,
} from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { Chart, registerables } from 'chart.js';
import { Subscription } from 'rxjs';

import {
  DashboardService,
  DashboardSummary,
} from '../../services/dashboard.service';
import { Sidebar } from '../../shared/sidebar';

Chart.register(...registerables);

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [
    DecimalPipe,
    MatButtonModule,
    MatProgressSpinnerModule,
    Sidebar,
  ],
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.scss',
})
export class Dashboard implements OnInit, OnDestroy {
  private readonly dashboardService = inject(DashboardService);

  readonly summary = signal<DashboardSummary | null>(null);
  readonly loading = signal(true);
  readonly error = signal('');

  @ViewChild('verdictChart')
  verdictChartRef?: ElementRef<HTMLCanvasElement>;

  @ViewChild('severityChart')
  severityChartRef?: ElementRef<HTMLCanvasElement>;

  private verdictChart?: Chart;
  private severityChart?: Chart;
  private request?: Subscription;
  private animationFrame?: number;

  ngOnInit(): void {
    this.loadDashboard();
  }

  loadDashboard(): void {
    this.request?.unsubscribe();

    this.loading.set(true);
    this.error.set('');

    this.request = this.dashboardService.getSummary().subscribe({
      next: (data) => {
        this.summary.set(data);
        this.loading.set(false);

        if (this.animationFrame !== undefined) {
          cancelAnimationFrame(this.animationFrame);
        }

        this.animationFrame = requestAnimationFrame(() => {
          this.renderCharts(data);
        });
      },

      error: () => {
        this.loading.set(false);
        this.error.set(
          'Unable to load dashboard data. Please try again.',
        );
      },
    });
  }

  refresh(): void {
    this.loadDashboard();
  }

  private renderCharts(data: DashboardSummary): void {
    this.destroyCharts();

    if (this.verdictChartRef) {
      this.verdictChart = new Chart(
        this.verdictChartRef.nativeElement,
        {
          type: 'doughnut',

          data: {
            labels: ['Phishing', 'Spam', 'Benign'],

            datasets: [
              {
                data: [
                  data.phishing_reports,
                  data.spam_reports,
                  data.benign_reports,
                ],

                backgroundColor: [
                  '#fb7185',
                  '#fbbf24',
                  '#34d399',
                ],

                borderColor: '#111c2e',
                borderWidth: 4,
                hoverOffset: 8,
              },
            ],
          },

          options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '72%',

            plugins: {
              legend: {
                position: 'bottom',

                labels: {
                  color: '#dbe6f5',
                  padding: 20,
                  usePointStyle: true,
                  pointStyle: 'circle',

                  font: {
                    size: 13,
                  },
                },
              },
            },
          },
        },
      );
    }

    if (this.severityChartRef) {
      this.severityChart = new Chart(
        this.severityChartRef.nativeElement,
        {
          type: 'bar',

          data: {
            labels: ['Critical', 'High', 'Medium', 'Low'],

            datasets: [
              {
                label: 'Reports',

                data: [
                  data.severity_distribution['critical'] ?? 0,
                  data.severity_distribution['high'] ?? 0,
                  data.severity_distribution['medium'] ?? 0,
                  data.severity_distribution['low'] ?? 0,
                ],

                backgroundColor: [
                  '#fb7185',
                  '#fb923c',
                  '#fbbf24',
                  '#60a5fa',
                ],

                borderRadius: 7,
                maxBarThickness: 65,
              },
            ],
          },

          options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
              legend: {
                display: false,
              },
            },

            scales: {
              x: {
                grid: {
                  display: false,
                },

                ticks: {
                  color: '#94a6bf',
                },
              },

              y: {
                beginAtZero: true,

                grid: {
                  color: '#23334b',
                },

                ticks: {
                  color: '#94a6bf',
                  precision: 0,
                },
              },
            },
          },
        },
      );
    }
  }

  private destroyCharts(): void {
    this.verdictChart?.destroy();
    this.severityChart?.destroy();
  }

  ngOnDestroy(): void {
    this.request?.unsubscribe();

    if (this.animationFrame !== undefined) {
      cancelAnimationFrame(this.animationFrame);
    }

    this.destroyCharts();
  }
}