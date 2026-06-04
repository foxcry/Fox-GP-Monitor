import { Component, OnInit, CUSTOM_ELEMENTS_SCHEMA } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router';
import { PoWidgetModule, PoInfoModule, PoButtonModule, PoDividerModule, PoLoadingModule, PoPageModule, PoNotificationService } from '@po-ui/ng-components';
import { JobsService } from '../../services/jobs.service';
import { Stats } from '../../models/job.model';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  schemas: [CUSTOM_ELEMENTS_SCHEMA],
  imports: [
    CommonModule,
    RouterModule,
    PoWidgetModule,
    PoInfoModule,
    PoButtonModule,
    PoDividerModule,
    PoLoadingModule,
    PoPageModule
  ],
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.css']
})
export class DashboardComponent implements OnInit {
  stats: Stats = { total: 0, novas: 0, visualizadas: 0, inscritas: 0 };
  loading = false;
  hasError = false;
  collecting = false;

  chartCategories: { label: string; value: number; color: string }[] = [];

  constructor(
    private jobsService: JobsService,
    private poNotification: PoNotificationService,
    private router: Router
  ) {}

  ngOnInit() {
    this.loadStats();
  }

  loadStats() {
    this.loading = true;
    this.hasError = false;
    this.jobsService.getStats().subscribe({
      next: (res) => {
        this.stats = res;
        this.chartCategories = [
          { label: 'Novas', value: res.novas, color: '#ffa726' },
          { label: 'Visualizadas', value: res.visualizadas, color: '#42a5f5' },
          { label: 'Inscritas', value: res.inscritas, color: '#66bb6a' }
        ];
        this.loading = false;
      },
      error: () => {
        this.loading = false;
        this.hasError = true;
        this.poNotification.error('Erro ao carregar estatísticas');
      }
    });
  }

  runCollection() {
    if (!window.confirm('Deseja executar a coleta de vagas agora?')) return;
    this.collecting = true;
    this.jobsService.runCollection().subscribe({
      next: (res) => {
        this.collecting = false;
        this.poNotification.success(`Coleta concluída! ${res.inserted} nova(s) vaga(s) encontrada(s).`);
        setTimeout(() => this.router.navigate(['/vagas']), 1500);
        this.loadStats();
      },
      error: () => {
        this.collecting = false;
        this.poNotification.error('Erro ao executar coleta');
      }
    });
  }

  retry() {
    this.loadStats();
  }

  filterNovas() {
    this.router.navigate(['/vagas'], { queryParams: { filter: 'novas' } });
  }

  getPercent(value: number): string {
    return this.stats.total > 0 ? ((value / this.stats.total) * 100).toFixed(0) + '%' : '0%';
  }

  getBarWidth(value: number): number {
    return this.stats.total > 0 ? (value / this.stats.total) * 100 : 0;
  }
}
