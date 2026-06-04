import { Component } from '@angular/core';

@Component({
  selector: 'app-root',
  standalone: false,
  templateUrl: './app.component.html',
  styleUrl: './app.component.css'
})
export class AppComponent {
  readonly menus = [
    { label: 'Vagas', link: '/vagas', icon: 'an an-briefcase' },
    { label: 'Dashboard', link: '/dashboard', icon: 'an an-chart-bar' }
  ];
}