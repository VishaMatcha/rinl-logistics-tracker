import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { DomSanitizer, SafeResourceUrl } from '@angular/platform-browser';

/**
 * Embeds the Plotly Dash analytics app (running separately on :8050)
 * inside the Angular dashboard via an iframe. This is the simplest way
 * to combine a Python data-viz app with an Angular SPA without
 * re-implementing the charts in TypeScript.
 */
@Component({
  selector: 'app-analytics',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './analytics.component.html',
  styleUrl: './analytics.component.css',
})
export class AnalyticsComponent {
  dashUrl: SafeResourceUrl;

  constructor(private sanitizer: DomSanitizer) {
    this.dashUrl = this.sanitizer.bypassSecurityTrustResourceUrl('http://localhost:8050');
  }
}
