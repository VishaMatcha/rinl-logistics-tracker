import { Injectable, OnDestroy } from '@angular/core';
import { Subject, Observable } from 'rxjs';
import { environment } from '../../../environments/environment';
import { AuthService } from '../../core/auth/auth.service';
import { LiveLocationEvent } from './shipment.models';

/**
 * Wraps the browser's native WebSocket in an RxJS Subject so components
 * can just do `wsService.events$.subscribe(...)` instead of dealing with
 * onmessage callbacks directly.
 *
 * Includes auto-reconnect with backoff: if the connection drops (laptop
 * sleeps, wifi blips, backend restarts), it tries to reconnect rather
 * than leaving the dashboard silently frozen.
 */
@Injectable({ providedIn: 'root' })
export class WebSocketService implements OnDestroy {
  private socket: WebSocket | null = null;
  private eventsSubject = new Subject<LiveLocationEvent>();
  private reconnectAttempts = 0;
  private maxReconnectDelayMs = 15000;
  private manuallyClosed = false;

  readonly events$: Observable<LiveLocationEvent> = this.eventsSubject.asObservable();

  constructor(private authService: AuthService) {}

  connect(): void {
    const token = this.authService.getAccessToken();
    if (!token) {
      console.warn('WebSocketService: no access token, skipping connect');
      return;
    }

    this.manuallyClosed = false;
    const url = `${environment.trackingWsUrl}?token=${encodeURIComponent(token)}`;
    this.socket = new WebSocket(url);

    this.socket.onopen = () => {
      this.reconnectAttempts = 0;
      console.log('Live tracking WebSocket connected');
    };

    this.socket.onmessage = (event: MessageEvent) => {
      try {
        const data: LiveLocationEvent = JSON.parse(event.data);
        this.eventsSubject.next(data);
      } catch (e) {
        console.error('Failed to parse WS message', e);
      }
    };

    this.socket.onclose = (event: CloseEvent) => {
      console.log(`WebSocket closed (code ${event.code})`);
      if (!this.manuallyClosed) {
        this.scheduleReconnect();
      }
    };

    this.socket.onerror = (event: Event) => {
      console.error('WebSocket error', event);
    };
  }

  private scheduleReconnect(): void {
    const delay = Math.min(1000 * 2 ** this.reconnectAttempts, this.maxReconnectDelayMs);
    this.reconnectAttempts++;
    setTimeout(() => {
      if (!this.manuallyClosed) {
        console.log(`Attempting WebSocket reconnect (attempt ${this.reconnectAttempts})`);
        this.connect();
      }
    }, delay);
  }

  disconnect(): void {
    this.manuallyClosed = true;
    this.socket?.close();
    this.socket = null;
  }

  ngOnDestroy(): void {
    this.disconnect();
    this.eventsSubject.complete();
  }
}
