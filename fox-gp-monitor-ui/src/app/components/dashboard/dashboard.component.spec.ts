import { ComponentFixture, TestBed } from '@angular/core/testing';
import { HttpClientTestingModule } from '@angular/common/http/testing';
import { RouterTestingModule } from '@angular/router/testing';
import { BrowserAnimationsModule } from '@angular/platform-browser/animations';
import { of } from 'rxjs';
import { DashboardComponent } from './dashboard.component';
import { JobsService } from '../../services/jobs.service';
import { PoWidgetModule, PoInfoModule, PoButtonModule, PoDividerModule, PoLoadingModule, PoPageModule } from '@po-ui/ng-components';

describe('DashboardComponent', () => {
  let component: DashboardComponent;
  let fixture: ComponentFixture<DashboardComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [
        HttpClientTestingModule,
        RouterTestingModule,
        BrowserAnimationsModule,
        PoWidgetModule,
        PoInfoModule,
        PoButtonModule,
        PoDividerModule,
        PoLoadingModule,
        PoPageModule,
        DashboardComponent
      ]
    }).compileComponents();

    fixture = TestBed.createComponent(DashboardComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should have zero stats on init', () => {
    expect(component.stats.total).toBe(0);
    expect(component.stats.novas).toBe(0);
  });

  it('should calculate percent correctly', () => {
    component.stats = { total: 100, novas: 25, visualizadas: 50, inscritas: 25 };
    expect(component.getPercent(25)).toBe('25%');
    expect(component.getPercent(50)).toBe('50%');
  });

  it('should return 0% when total is zero', () => {
    expect(component.getPercent(10)).toBe('0%');
  });

  it('should call getStats on loadStats', () => {
    const service = TestBed.inject(JobsService);
    spyOn(service, 'getStats').and.returnValue(of({ total: 5, novas: 2, visualizadas: 2, inscritas: 1 }));
    component.loadStats();
    expect(service.getStats).toHaveBeenCalled();
    expect(component.stats.total).toBe(5);
    expect(component.stats.novas).toBe(2);
  });

  it('should call runCollection on runCollection', () => {
    const service = TestBed.inject(JobsService);
    spyOn(service, 'runCollection').and.returnValue(of({ success: true, inserted: 3 }));
    component.runCollection();
    expect(service.runCollection).toHaveBeenCalled();
  });
});
