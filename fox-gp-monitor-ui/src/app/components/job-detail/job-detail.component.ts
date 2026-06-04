import { Component, OnInit, CUSTOM_ELEMENTS_SCHEMA } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterModule } from '@angular/router';
import { PoPageModule, PoWidgetModule, PoInfoModule, PoButtonModule, PoDividerModule, PoLoadingModule, PoTagModule, PoFieldModule, PoNotificationService } from '@po-ui/ng-components';
import { JobsService } from '../../services/jobs.service';
import { Job, getJobStatusType, getJobStatusLabel } from '../../models/job.model';
import { formatDate } from '../../utils/format';

@Component({
  selector: 'app-job-detail',
  standalone: true,
  schemas: [CUSTOM_ELEMENTS_SCHEMA],
  imports: [
    CommonModule,
    RouterModule,
    PoPageModule,
    PoWidgetModule,
    PoInfoModule,
    PoButtonModule,
    PoDividerModule,
    PoLoadingModule,
    PoTagModule,
    PoFieldModule
  ],
  templateUrl: './job-detail.component.html',
  styleUrls: ['./job-detail.component.css']
})
export class JobDetailComponent implements OnInit {
  job: Job | null = null;
  loading = false;
  error = '';

  readonly formatDate = formatDate;
  readonly getJobStatusType = getJobStatusType;
  readonly getJobStatusLabel = getJobStatusLabel;

  constructor(
    private route: ActivatedRoute,
    private jobsService: JobsService,
    private poNotification: PoNotificationService
  ) {}

  ngOnInit() {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    if (id) {
      this.loadJob(id);
    }
  }

  loadJob(id: number) {
    this.loading = true;
    this.jobsService.getJob(id).subscribe({
      next: (job) => {
        this.job = job;
        this.loading = false;
        if (!job.visualizada) {
          this.jobsService.markAsViewed(job.id).subscribe({
            error: () => this.poNotification.error('Erro ao marcar como visualizada')
          });
        }
      },
      error: () => {
        this.error = 'Vaga não encontrada';
        this.loading = false;
        this.poNotification.error('Erro ao carregar detalhes da vaga');
      }
    });
  }

  retry() {
    this.error = '';
    const id = Number(this.route.snapshot.paramMap.get('id'));
    if (id) this.loadJob(id);
  }

  markAsViewed() {
    if (this.job) {
      this.jobsService.markAsViewed(this.job.id).subscribe({
        next: () => {
          if (this.job) {
            this.job.visualizada = true;
            this.poNotification.success('Vaga marcada como visualizada');
          }
        },
        error: () => this.poNotification.error('Erro ao marcar como visualizada')
      });
    }
  }

  markAsApplied() {
    if (this.job) {
      this.jobsService.markAsApplied(this.job.id).subscribe({
        next: () => {
          if (this.job) {
            this.job.inscrito = true;
            this.job.aplicado_em = new Date().toISOString();
            this.poNotification.success('Vaga marcada como inscrita');
          }
        },
        error: () => this.poNotification.error('Erro ao marcar como inscrito')
      });
    }
  }

  getLocation(): string {
    if (!this.job) return '-';
    if (this.job.city && this.job.state) return `${this.job.city}/${this.job.state}`;
    if (this.job.city) return this.job.city;
    if (this.job.workplace_type === 'remote') return 'Remoto';
    return '-';
  }

  openLink() {
    if (this.job?.url) {
      window.open(this.job.url, '_blank');
    }
  }
}
