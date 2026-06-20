import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { AuthService } from '../auth/auth.service';

/**
 * Functional route guard. Any route with `canActivate: [authGuard]` is
 * inaccessible unless the user has a stored token — redirects to /login
 * otherwise. This is the frontend half of "only logged-in users can
 * access their own data"; the backend JWT checks are the half that
 * actually enforces it (a guard alone is just UX, never trust the client).
 */
export const authGuard: CanActivateFn = () => {
  const authService = inject(AuthService);
  const router = inject(Router);

  if (authService.isLoggedIn()) {
    return true;
  }
  router.navigate(['/login']);
  return false;
};
