import { ComponentFixture, TestBed } from '@angular/core/testing';
import { HttpClientTestingModule } from '@angular/common/http/testing';
import { RouterTestingModule } from '@angular/router/testing';
import { BrowserAnimationsModule } from '@angular/platform-browser/animations';
import { JobDetailComponent } from './job-detail.component';
import { PoPageModule, PoWidgetModule, PoInfoModule, PoButtonModule, PoDividerModule, PoLoadingModule, PoTagModule, PoFieldModule } from '@po-ui/ng-components';

describe('JobDetailComponent', () => {
  let component: JobDetailComponent;
  let fixture: ComponentFixture<JobDetailComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [
        HttpClientTestingModule,
        RouterTestingModule,
        BrowserAnimationsModule,
        PoPageModule,
        PoWidgetModule,
        PoInfoModule,
        PoButtonModule,
        PoDividerModule,
        PoLoadingModule,
        PoTagModule,
        PoFieldModule,
        JobDetailComponent
      ]
    }).compileComponents();

    fixture = TestBed.createComponent(JobDetailComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should format date in pt-BR locale', () => {
    const d = new Date('2024-01-15T10:30:00Z');
    const formatted = component.formatDate(d.toISOString());
    expect(formatted).toContain('15/01/2024');
    expect(formatted).toMatch(/\d{2}:\d{2}/);
  });

  it('should return dash for null date', () => {
    expect(component.formatDate(undefined)).toBe('-');
  });

  it('should get location for remote job', () => {
    const job = { workplace_type: 'remote', city: null, state: null } as any;
    component.job = job;
    expect(component.getLocation()).toBe('Remoto');
  });

  it('should get location for city/state job', () => {
    const job = { city: 'São Paulo', state: 'SP' } as any;
    component.job = job;
    expect(component.getLocation()).toBe('São Paulo/SP');
  });
});
