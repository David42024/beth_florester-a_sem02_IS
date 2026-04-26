import { Component } from '@angular/core';
import { AuthService } from './core/auth/auth.service';
import { CartService } from './core/cart.service';

@Component({
  selector: 'app-root',
  standalone: false,
  template: `
    <mat-toolbar color="primary" class="main-header">
      <div class="header-container">
        <div class="logo-section" routerLink="/" style="cursor: pointer;">
          <span class="logo-icon">🌿</span>
          <div class="logo-text-wrapper">
            <span class="logo-text">Bhet</span>
            <small>Florestería</small>
          </div>
        </div>
        
        <span class="spacer"></span>
        
        <nav class="nav-links">
          <ng-container *ngIf="auth.isLoggedIn(); else noLogin">
            <button mat-button routerLink="/productos" routerLinkActive="active-link">
              <mat-icon>local_florist</mat-icon> Catálogo
            </button>
            <button mat-icon-button routerLink="/carrito" matTooltip="Mi Carrito" class="cart-btn">
              <mat-icon [matBadge]="cart.cartCount$ | async" matBadgeColor="accent" [matBadgeHidden]="(cart.cartCount$ | async) === 0">
                shopping_cart
              </mat-icon>
            </button>
            <button mat-icon-button [matMenuTriggerFor]="userMenu">
              <mat-icon>account_circle</mat-icon>
            </button>
            
            <mat-menu #userMenu="matMenu" class="user-dropdown">
              <div class="user-info-header" mat-menu-item disabled>
                <mat-icon>person</mat-icon>
                <span>{{ auth.currentUser.nombre }}</span>
              </div>
              <mat-divider></mat-divider>
              <button mat-menu-item routerLink="/pedidos">
                <mat-icon>inventory_2</mat-icon>
                <span>Mis Pedidos</span>
              </button>
              <button mat-menu-item *ngIf="auth.isAdmin()" routerLink="/admin/reportes" class="admin-link">
                <mat-icon>analytics</mat-icon>
                <span>Dashboard Admin</span>
              </button>
              <mat-divider></mat-divider>
              <button mat-menu-item (click)="logout()">
                <mat-icon>logout</mat-icon>
                <span>Cerrar sesión</span>
              </button>
            </mat-menu>
          </ng-container>
          
          <ng-template #noLogin>
            <button mat-button routerLink="/login" class="login-btn">Iniciar sesión</button>
            <button mat-raised-button color="primary" routerLink="/register" class="register-btn">Registrarse</button>
          </ng-template>
        </nav>
      </div>
    </mat-toolbar>
    
    <main class="content-wrapper">
      <router-outlet></router-outlet>
    </main>
    
    <footer class="main-footer">
      <p>&copy; 2026 Bhet Florestería - Naturaleza y Elegancia</p>
    </footer>
  `,
  styles: [`
    .main-header {
      position: sticky;
      top: 0;
      z-index: 1000;
      height: 80px !important;
      padding: 0 !important;
      background: white !important;
      border-bottom: 1px solid rgba(0,0,0,0.05);
    }
    .header-container {
      display: flex;
      align-items: center;
      width: 100%;
      max-width: 1200px;
      margin: 0 auto;
      padding: 0 20px;
    }
    .logo-section {
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .logo-icon { font-size: 2rem; }
    .logo-text-wrapper {
      display: flex;
      flex-direction: column;
    }
    .logo-text {
      font-family: 'Poppins', sans-serif;
      font-weight: 600;
      font-size: 1.5rem;
      color: var(--primary-green);
      letter-spacing: -0.5px;
      line-height: 1;
    }
    .logo-text-wrapper small {
      font-weight: 300;
      font-size: 0.85rem;
      color: var(--text-muted);
      margin-top: 2px;
    }
    .spacer { flex: 1 1 auto; }
    .nav-links {
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .active-link {
      color: var(--primary-green) !important;
      font-weight: 600;
    }
    .cart-btn {
      margin: 0 5px;
    }
    .content-wrapper {
      min-height: calc(100vh - 180px);
      max-width: 1200px;
      margin: 20px auto;
      padding: 0 20px;
    }
    .main-footer {
      text-align: center;
      padding: 30px;
      background: #f1f3f1;
      color: var(--text-muted);
      font-size: 0.9rem;
      border-top: 1px solid #e0e0e0;
    }
    .admin-link { color: var(--gold-detail); }
    .login-btn { color: var(--text-main); }
    .register-btn { margin-left: 10px; }
    
    @media (max-width: 600px) {
      .logo-text-wrapper { display: none; }
      .header-container { padding: 0 10px; }
    }
  `]
})
export class AppComponent {
  constructor(public auth: AuthService, public cart: CartService) {}

  logout() {
    this.auth.logout();
    this.cart.vaciarCarritoLocal();
    window.location.reload();
  }
}
