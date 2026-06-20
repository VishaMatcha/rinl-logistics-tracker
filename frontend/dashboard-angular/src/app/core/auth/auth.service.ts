import { Injectable, computed, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { Observable, tap } from 'rxjs';
import { environment } from '../../../environments/environment';
import { LoginRequest, RegisterRequest, TokenPair, User } from './auth.models';

const ACCESS_TOKEN_KEY = 'rinl_access_token';
const REFRESH_TOKEN_KEY = 'rinl_refresh_token';
const USER_KEY = 'rinl_user';

/**
 * Holds the logged-in user's tokens and profile. Tokens live in
 * localStorage so a page refresh doesn't log the user out — a deliberate
 * tradeoff for a demo app (a production app might prefer httpOnly
 * cookies to reduce XSS exposure, but that needs backend changes too).
 *
 * currentUser is an Angular signal so any component can reactively
 * read "am I logged in / what's my role" without manually subscribing.
 */
@Injectable({ providedIn: 'root' })
export class AuthService {
  private currentUserSignal = signal<User | null>(this.loadUserFromStorage());

  readonly currentUser = this.currentUserSignal.asReadonly();
  readonly isLoggedIn = computed(() => this.currentUserSignal() !== null);
  readonly isManager = computed(() => this.currentUserSignal()?.role === 'manager');

  constructor(private http: HttpClient, private router: Router) {}

  private loadUserFromStorage(): User | null {
    const raw = localStorage.getItem(USER_KEY);
    return raw ? (JSON.parse(raw) as User) : null;
  }

  login(payload: LoginRequest): Observable<TokenPair> {
    return this.http.post<TokenPair>(`${environment.authApiUrl}/login`, payload).pipe(
      tap((tokens) => {
        this.storeTokens(tokens);
        this.fetchAndStoreProfile().subscribe();
      })
    );
  }

  register(payload: RegisterRequest): Observable<User> {
    return this.http.post<User>(`${environment.authApiUrl}/register`, payload);
  }

  fetchAndStoreProfile(): Observable<User> {
    return this.http.get<User>(`${environment.authApiUrl}/me`).pipe(
      tap((user) => {
        localStorage.setItem(USER_KEY, JSON.stringify(user));
        this.currentUserSignal.set(user);
      })
    );
  }

  refreshAccessToken(): Observable<TokenPair> {
    const refreshToken = this.getRefreshToken();
    return this.http
      .post<TokenPair>(`${environment.authApiUrl}/refresh`, { refresh_token: refreshToken })
      .pipe(tap((tokens) => this.storeTokens(tokens)));
  }

  storeTokens(tokens: TokenPair): void {
    localStorage.setItem(ACCESS_TOKEN_KEY, tokens.access_token);
    localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh_token);
  }

  getAccessToken(): string | null {
    return localStorage.getItem(ACCESS_TOKEN_KEY);
  }

  getRefreshToken(): string | null {
    return localStorage.getItem(REFRESH_TOKEN_KEY);
  }

  logout(): void {
    localStorage.removeItem(ACCESS_TOKEN_KEY);
    localStorage.removeItem(REFRESH_TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    this.currentUserSignal.set(null);
    this.router.navigate(['/login']);
  }
}
