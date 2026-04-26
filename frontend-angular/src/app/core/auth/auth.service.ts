import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, tap } from 'rxjs';
import { environment } from 'src/environments/environment';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private apiUrl = environment.apiUrl;
  private tokenKey = 'access_token';
  private rolKey = 'user_rol';
  private nombreKey = 'user_nombre';

  constructor(private http: HttpClient) {}

  login(email: string, password: string): Observable<any> {
    return this.http.post(`${this.apiUrl}/usuarios/login`, { email, password }).pipe(
      tap((res: any) => {
        localStorage.setItem(this.tokenKey, res.access_token);
        const payload = JSON.parse(atob(res.access_token.split('.')[1]));
        localStorage.setItem(this.rolKey, payload.rol || 'cliente');
        localStorage.setItem(this.nombreKey, payload.nombre || 'Usuario');
      })
    );
  }

  register(user: { nombre: string; email: string; password: string }): Observable<any> {
    return this.http.post(`${this.apiUrl}/usuarios/register`, user);
  }

  logout(): void {
    localStorage.removeItem(this.tokenKey);
    localStorage.removeItem(this.rolKey);
    localStorage.removeItem(this.nombreKey);
  }

  isLoggedIn(): boolean {
    return !!localStorage.getItem(this.tokenKey);
  }

  getToken(): string | null {
    return localStorage.getItem(this.tokenKey);
  }

  isAdmin(): boolean {
    return localStorage.getItem(this.rolKey) === 'admin';
  }

  get currentUser() {
    return {
      nombre: localStorage.getItem(this.nombreKey),
      rol: localStorage.getItem(this.rolKey)
    };
  }
}