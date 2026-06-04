import { ComponentFixture, TestBed } from '@angular/core/testing';
import { HttpClientTestingModule } from '@angular/common/http/testing';
import { RouterTestingModule } from '@angular/router/testing';
import { BrowserAnimationsModule } from '@angular/platform-browser/animations';
import { of } from 'rxjs';
import { JobListComponent } from './job-list.component';
import { JobsService } from '../../services/jobs.service';
import { PoTableModule, PoButtonModule, PoTagModule, PoSearchModule, PoDividerModule, PoLoadingModule, PoPageModule, PoWidgetModule, PoInfoModule } from '@po-ui/ng-components';
import { FormsModule } from '@angular/forms';

describe('JobListComponent', () => {
  let component: JobListComponent;
  let fixture: ComponentFixture<JobListComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [
        HttpClientTestingModule,
        RouterTestingModule,
        BrowserAnimationsModule,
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
        JobListComponent
      ]
    }).compileComponents();

    fixture = TestBed.createComponent(JobListComponent);
    component = fixture.componentInstance;
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should have columns defined', () => {
    expect(component.columns.length).toBeGreaterThan(0);
  });

  it('should have stats with zero values on init', () => {
    expect(component.stats.total).toBe(0);
    expect(component.stats.novas).toBe(0);
    expect(component.stats.visualizadas).toBe(0);
    expect(component.stats.inscritas).toBe(0);
  });

  it('should get status text correctly', () => {
    const jobNova = { id: 1, visualizada: false, inscrito: false } as any;
    expect(component.getStatus(jobNova)).toBe('Nova');

    const jobVista = { id: 1, visualizada: true, inscrito: false } as any;
    expect(component.getStatus(jobVista)).toBe('Visto');

    const jobInscrita = { id: 1, visualizada: true, inscrito: true } as any;
    expect(component.getStatus(jobInscrita)).toBe('Visto, Inscrito');
  });

  it('should get status type correctly', () => {
    const jobNova = { inscrito: false, visualizada: false } as any;
    expect(component.getStatusType(jobNova)).toBe('warning');

    const jobVista = { inscrito: false, visualizada: true } as any;
    expect(component.getStatusType(jobVista)).toBe('info');

    const jobInscrita = { inscrito: true } as any;
    expect(component.getStatusType(jobInscrita)).toBe('success');
  });

  it('should call getJobs on loadJobs', () => {
    const service = TestBed.inject(JobsService);
    spyOn(service, 'getJobs').and.returnValue(of({ jobs: [], total: 0 }));
    component.loadJobs();
    expect(service.getJobs).toHaveBeenCalled();
  });

  it('should update currentFilter on filter methods', () => {
    component.filterNovas();
    expect(component.currentFilter).toBe('novas');
    component.filterVisualizadas();
    expect(component.currentFilter).toBe('visualizadas');
    component.filterInscritas();
    expect(component.currentFilter).toBe('inscritas');
    component.filterTodas();
    expect(component.currentFilter).toBe('todas');
  });
});
