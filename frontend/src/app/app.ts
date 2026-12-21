import { HttpClient } from '@angular/common/http';
import { Component, inject, OnInit, signal } from '@angular/core';
import { RouterOutlet } from '@angular/router';

interface HealthStatus {
  status: string;
}

@Component({
  imports: [RouterOutlet],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App implements OnInit {
  private readonly http = inject(HttpClient);

  // API は相対パスで呼ぶ。本番は同じオリジン、手元では ng serve が backend に中継する
  protected readonly apiStatus = signal('確認中');

  ngOnInit(): void {
    this.http.get<HealthStatus>('/api/health').subscribe({
      next: (health) => this.apiStatus.set(health.status),
      error: () => this.apiStatus.set('応答なし'),
    });
  }
}
