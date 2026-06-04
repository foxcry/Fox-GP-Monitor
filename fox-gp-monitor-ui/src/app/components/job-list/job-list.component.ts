import { Component, OnInit, CUSTOM_ELEMENTS_SCHEMA } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { PoTableModule, PoButtonModule, PoTagModule, PoSearchModule, PoDividerModule, PoLoadingModule, PoPageModule, PoWidgetModule, PoInfoModule, PoModalModule, PoNotificationService } from '@po-ui/ng-components';
import { JobsService } from '../../services/jobs.service';
import { Job, Stats, JobFilters, getJobStatusType, getJobStatusLabel } from '../../models/job.model';
import { formatDate } from '../../utils/format';

@Component({
  selector: 'app-job-list',
  standalone: true,
  schemas: [CUSTOM_ELEMENTS_SCHEMA],
  imports: [
    CommonModule,
    RouterModule,
    FormsModule,
    PoTableModule,
    PoButtonModule,
    PoTagModule,
    PoSearchModule,
    PoDividerModule,
    PoLoadingModule,
    PoPageModule,
    PoWidgetModule,
    PoInfoModule,
    PoModalModule
  ],
  templateUrl: './job-list.component.html',
  styleUrls: ['./job-list.component.css']
})
export class JobListComponent implements OnInit {
  jobs: Job[] = [];
  total = 0;
  stats: Stats = { total: 0, novas: 0, visualizadas: 0, inscritas: 0 };
  loading = false;
  hasError = false;
  searchValue = '';
  currentFilter = 'todas';
  selectedItems: Job[] = [];
  bulkLoading = false;
  selectedJobForModal: Job | null = null;
  page = 1;
  pageSize = 50;

  get showModal(): boolean {
    return this.selectedJobForModal !== null;
  }

  readonly columns = [
    { property: 'id', label: 'ID', width: '6%' },
    { property: 'company', label: 'Empresa', width: '18%' },
    { property: 'name', label: 'Vaga', width: '28%' },
    { property: 'workplace_type', label: 'Tipo', width: '8%' },
    {
      property: 'published_date',
      label: 'Publicação',
      width: '10%',
      type: 'date' as const
    },
    {
      property: 'status',
      label: 'Status',
      width: '10%'
    },
    {
      property: 'actions',
      label: 'Ações',
      width: '18%'
    }
  ];

  readonly formatDate = formatDate;
  readonly getJobStatusType = getJobStatusType;
  readonly getJobStatusLabel = getJobStatusLabel;

  constructor(
    private jobsService: JobsService,
    private poNotification: PoNotificationService,
    private router: Router
  ) {}

  ngOnInit() {
    this.loadJobs();
    this.loadStats();
  }

  loadJobs() {
    this.loading = true;
    this.hasError = false;
    this.selectedItems = [];
    const filters: JobFilters = { limit: this.pageSize, offset: (this.page - 1) * this.pageSize };
    if (this.currentFilter === 'novas') filters.novas = true;
    else if (this.currentFilter === 'visualizadas') filters.visualizadas = true;
    else if (this.currentFilter === 'inscritas') filters.inscritas = true;
    if (this.searchValue) filters.search = this.searchValue;

    this.jobsService.getJobs(filters).subscribe({
      next: (res) => {
        this.jobs = res.jobs;
        this.total = res.total;
        this.loading = false;
      },
      error: () => {
        this.loading = false;
        this.hasError = true;
        this.poNotification.error('Erro ao carregar vagas');
      }
    });
  }

  loadStats() {
    this.jobsService.getStats().subscribe({
      next: (res) => this.stats = res,
      error: () => this.poNotification.error('Erro ao carregar estatísticas')
    });
  }

  filterNovas() { this.currentFilter = 'novas'; this.loadJobs(); }
  filterVisualizadas() { this.currentFilter = 'visualizadas'; this.loadJobs(); }
  filterInscritas() { this.currentFilter = 'inscritas'; this.loadJobs(); }
  filterTodas() { this.currentFilter = 'todas'; this.loadJobs(); }

  onSearch() { this.loadJobs(); }

  clearSearch() { this.searchValue = ''; this.loadJobs(); }

  onSelectedChange(selected: Job[]) {
    this.selectedItems = selected;
  }

  get selectedIds(): number[] {
    return this.selectedItems.map(j => j.id);
  }

  viewDescription(job: Job) {
    this.selectedJobForModal = job;
  }

  closeModal() {
    this.selectedJobForModal = null;
  }

  windowOpen(url: string | undefined) {
    if (url) window.open(url, '_blank');
  }

  markAsViewed(job: Job) {
    this.jobsService.markAsViewed(job.id).subscribe({
      next: () => {
        job.visualizada = true;
        this.poNotification.success('Vaga marcada como visualizada');
        this.loadStats();
      },
      error: () => this.poNotification.error('Erro ao marcar como visualizada')
    });
  }

  bulkMarkAsViewed() {
    const ids = this.selectedItems.map(j => j.id);
    if (ids.length === 0) return;
    if (!window.confirm(`Deseja marcar ${ids.length} vaga(s) como visualizada(s)?`)) return;
    this.bulkLoading = true;
    this.jobsService.bulkMarkAsViewed(ids).subscribe({
      next: () => {
        this.jobs.forEach(j => {
          if (this.selectedItems.some(s => s.id === j.id)) {
            j.visualizada = true;
          }
        });
        this.selectedItems = [];
        this.bulkLoading = false;
        this.poNotification.success(`${ids.length} vaga(s) marcada(s) como visualizada(s)`);
        this.loadStats();
      },
      error: () => {
        this.bulkLoading = false;
        this.poNotification.error('Erro ao marcar vagas como visualizadas');
      }
    });
  }

  goToDetail(jobId: number) {
    this.router.navigate(['/vagas', jobId]);
  }

  goToPage(page: number) {
    this.page = page;
    this.loadJobs();
  }

  get totalPages(): number {
    return Math.ceil(this.total / this.pageSize) || 1;
  }

  retry() {
    this.loadJobs();
  }
}
