import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { App } from './app';

describe('App', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [App],
      providers: [provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
  });

  // 画面から API に届くかを、利用者が最初に開く画面で確かめられるようにするため。
  it('HEALTH-3 画面を開くと API の状態を取得して表示する', async () => {
    const fixture = TestBed.createComponent(App);
    const http = TestBed.inject(HttpTestingController);

    fixture.detectChanges();
    http.expectOne('/api/health').flush({ status: 'ok' });
    await fixture.whenStable();

    const status = (fixture.nativeElement as HTMLElement).querySelector(
      '[data-testid="api-status"]',
    );
    expect(status?.textContent).toBe('ok');
    http.verify();
  });
});
