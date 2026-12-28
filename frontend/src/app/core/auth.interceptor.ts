import { inject } from '@angular/core';

import {
  HttpInterceptorFn,
  HttpErrorResponse
} from '@angular/common/http';

import {
  catchError,
  throwError
} from 'rxjs';

import { AuthService } from '../services/auth.service';
import { environment } from '../../environments/environment';

export const authInterceptor: HttpInterceptorFn = (
  request,
  next
) => {

  const authService = inject(AuthService);

  const token = authService.getToken();

  const isApiRequest = request.url.startsWith(
    `${environment.apiUrl}/`
  );

  const isLoginRequest = request.url ===
    `${environment.apiUrl}/auth/login`;

  if (token && isApiRequest && !isLoginRequest) {
    request = request.clone({
      setHeaders: {
        Authorization: `Bearer ${token}`
      }
    });
  }

  return next(request).pipe(
    catchError((error: HttpErrorResponse) => {

      if (
        error.status === 401 &&
        isApiRequest &&
        !isLoginRequest
      ) {
        authService.logout();
      }

      return throwError(() => error);
    })
  );
};