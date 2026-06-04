export interface Job {
  id: number;
  name: string;
  company: string;
  description?: string;
  workplace_type?: string;
  city?: string;
  state?: string;
  job_type?: string;
  published_date?: string;
  updated_at?: string;
  url?: string;
  visualizada: boolean;
  inscrito: boolean;
  status_candidatura?: string;
  aplicado_em?: string;
  created_at?: string;
}

export interface JobListResponse {
  jobs: Job[];
  total: number;
  offset?: number;
}

export interface Stats {
  total: number;
  novas: number;
  visualizadas: number;
  inscritas: number;
}

export interface JobFilters {
  novas?: boolean;
  visualizadas?: boolean;
  inscritas?: boolean;
  limit?: number;
  offset?: number;
  search?: string;
}

export function getJobStatusType(job: Job): string {
  if (job.inscrito) return 'success';
  if (job.visualizada) return 'info';
  return 'warning';
}

export function getJobStatusLabel(job: Job): string {
  const parts: string[] = [];
  if (job.visualizada) parts.push('Visto');
  if (job.inscrito) parts.push('Inscrito');
  return parts.join(', ') || 'Nova';
}
