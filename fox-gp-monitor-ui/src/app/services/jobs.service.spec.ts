import { TestBed } from '@angular/core/testing';
import { HttpClientTestingModule, HttpTestingController } from '@angular/common/http/testing';
import { JobsService } from './jobs.service';

describe('JobsService', () => {
  let service: JobsService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [HttpClientTestingModule],
      providers: [JobsService]
    });
    service = TestBed.inject(JobsService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });

  it('should fetch jobs', () => {
    const mockResponse = {
      jobs: [
        { id: 1, name: 'Dev', company: 'Corp', visualizada: false, inscrito: false },
        { id: 2, name: 'Analista', company: 'Tech', visualizada: true, inscrito: false }
      ],
      total: 2
    };

    service.getJobs({ limit: 50 }).subscribe(res => {
      expect(res.jobs.length).toBe(2);
      expect(res.total).toBe(2);
    });

    const req = httpMock.expectOne('/api/jobs?limit=50');
    expect(req.request.method).toBe('GET');
    req.flush(mockResponse);
  });

  it('should fetch jobs with filters', () => {
    service.getJobs({ novas: true, search: 'python' }).subscribe();

    const req = httpMock.expectOne('/api/jobs?novas=true&search=python');
    expect(req.request.method).toBe('GET');
    req.flush({ jobs: [], total: 0 });
  });

  it('should fetch single job', () => {
    service.getJob(1).subscribe();

    const req = httpMock.expectOne('/api/jobs/1');
    expect(req.request.method).toBe('GET');
    req.flush({ id: 1, name: 'Dev' });
  });

  it('should mark as viewed', () => {
    service.markAsViewed(1).subscribe();

    const req = httpMock.expectOne('/api/jobs/1/view');
    expect(req.request.method).toBe('POST');
    req.flush({ success: true });
  });

  it('should mark as applied', () => {
    service.markAsApplied(1).subscribe();

    const req = httpMock.expectOne('/api/jobs/1/apply');
    expect(req.request.method).toBe('POST');
    req.flush({ success: true });
  });

  it('should fetch stats', () => {
    service.getStats().subscribe();

    const req = httpMock.expectOne('/api/stats');
    expect(req.request.method).toBe('GET');
    req.flush({ total: 10, novas: 3, visualizadas: 5, inscritas: 2 });
  });

  it('should trigger collection', () => {
    service.runCollection().subscribe();

    const req = httpMock.expectOne('/api/collect');
    expect(req.request.method).toBe('POST');
    req.flush({ success: true, inserted: 5 });
  });

  it('should handle error on getJobs', () => {
    const errorResponse = { status: 500, statusText: 'Server Error' };
    let errorCaught = false;

    service.getJobs({ limit: 50 }).subscribe({
      next: () => fail('expected error'),
      error: (err) => {
        errorCaught = true;
        expect(err.status).toBe(500);
      }
    });

    const req = httpMock.expectOne('/api/jobs?limit=50');
    req.flush('error', errorResponse);
    expect(errorCaught).toBeTrue();
  });
});
