import { Injectable, inject, signal } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Router } from '@angular/router';
import {
  Observable,
  catchError,
  switchMap,
  tap,
  throwError
} from 'rxjs';

import { environment } from '../../environments/environment';

export interface LoginResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export interface UserProfile {
  id: number;
  username: string;
  email: string;
  full_name: string;
  role: 'analyst' | 'soc_lead';
  is_active: boolean;
}

@Injectable({
  providedIn: 'root'
})
export class AuthService {

  private readonly http = inject(HttpClient);
  private readonly router = inject(Router);

  private readonly apiUrl = environment.apiUrl;

  private accessToken: string | null = null;

  readonly currentUser = signal<UserProfile | null>(null);

  login(
    username: string,
    password: string
  ): Observable<UserProfile> {

    const body = new HttpParams()
      .set('username', username)
      .set('password', password);

    return this.http.post<LoginResponse>(
      `${this.apiUrl}/auth/login`,
      body
    ).pipe(
      tap(response => {
        this.accessToken = response.access_token;
      }),

      switchMap(() => this.getProfile()),

      tap(user => {
        this.currentUser.set(user);
      }),

      catchError(error => {
        this.clearSession();
        return throwError(() => error);
      })
    );
  }

  getProfile(): Observable<UserProfile> {
    return this.http.get<UserProfile>(
      `${this.apiUrl}/auth/me`
    );
  }

  getToken(): string | null {
    return this.accessToken;
  }

  isAuthenticated(): boolean {
    return !!this.accessToken && !!this.currentUser();
  }

  isSocLead(): boolean {
    return this.currentUser()?.role === 'soc_lead';
  }

  clearSession(): void {
    this.accessToken = null;
    this.currentUser.set(null);
  }

  logout(): void {
    this.clearSession();
    void this.router.navigateByUrl('/login');
  }
}