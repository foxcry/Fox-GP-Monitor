import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable, throwError } from 'rxjs';
import { catchError, retry } from 'rxjs/operators';
import { Job, JobListResponse, Stats, JobFilters } from '../models/job.model';
import { environment } from '../../environments/environment';

@Injectable({
  providedIn: 'root'
})
export class JobsService {
  private apiUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  private handleError(operation: string) {
    return (err: any) => {
      console.error(`Erro ao ${operation}:`, err);
      return throwError(() => new Error(`Erro ao ${operation}`));
    };
  }

  getJobs(filters?: JobFilters): Observable<JobListResponse> {
    let params = new HttpParams();
    if (filters) {
      if (filters.novas) params = params.set('novas', 'true');
      if (filters.visualizadas) params = params.set('visualizadas', 'true');
      if (filters.inscritas) params = params.set('inscritas', 'true');
      if (filters.limit) params = params.set('limit', filters.limit.toString());
      if (filters.search) params = params.set('search', filters.search);
      if (filters.offset) params = params.set('offset', filters.offset.toString());
    }
    return this.http.get<JobListResponse>(`${this.apiUrl}/jobs`, { params }).pipe(
      retry(1),
      catchError(this.handleError('carregar vagas'))
    );
  }

  getJob(id: number): Observable<Job> {
    return this.http.get<Job>(`${this.apiUrl}/jobs/${id}`).pipe(
      retry(1),
      catchError(this.handleError('carregar detalhes da vaga'))
    );
  }

  markAsViewed(id: number): Observable<{ success: boolean }> {
    return this.http.post<{ success: boolean }>(`${this.apiUrl}/jobs/${id}/view`, {}).pipe(
      retry(1),
      catchError(this.handleError('marcar como visualizada'))
    );
  }

  markAsApplied(id: number): Observable<{ success: boolean }> {
    return this.http.post<{ success: boolean }>(`${this.apiUrl}/jobs/${id}/apply`, {}).pipe(
      retry(1),
      catchError(this.handleError('marcar como inscrito'))
    );
  }

  bulkMarkAsViewed(ids: number[]): Observable<{ success: boolean; updated: number }> {
    return this.http.post<{ success: boolean; updated: number }>(`${this.apiUrl}/jobs/bulk/view`, { ids }).pipe(
      retry(1),
      catchError(this.handleError('marcar vagas como visualizadas'))
    );
  }

  getStats(): Observable<Stats> {
    return this.http.get<Stats>(`${this.apiUrl}/stats`).pipe(
      retry(1),
      catchError(this.handleError('carregar estatísticas'))
    );
  }

  runCollection(): Observable<{ success: boolean; inserted: number }> {
    return this.http.post<{ success: boolean; inserted: number }>(`${this.apiUrl}/collect`, {}).pipe(
      retry(1),
      catchError(this.handleError('executar coleta'))
    );
  }
}
