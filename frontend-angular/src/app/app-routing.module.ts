import { NgModule } from '@angular/core';
import { RouterModule, Routes } from '@angular/router';
import { LoginComponent } from './features/auth/login/login.component';
import { RegisterComponent } from './features/auth/register/register.component';
import { ProductoListComponent } from './features/productos/producto-list/producto-list.component';
import { CarritoComponent } from './features/carrito/carrito.component';
import { PedidosComponent } from './features/pedidos/pedidos.component';
import { ProductoFormComponent } from './features/productos/producto-form/producto-form.component';
import { ReportesComponent } from './features/admin/reportes/reportes.component';
import { CheckoutComponent } from './features/checkout/checkout.component';
import { AuthGuard, AdminGuard } from './core/auth/auth.guard';

const routes: Routes = [
  { path: 'login', component: LoginComponent },
  { path: 'register', component: RegisterComponent },
  { path: 'productos', component: ProductoListComponent },
  { path: 'carrito', component: CarritoComponent, canActivate: [AuthGuard] },
  { path: 'checkout', component: CheckoutComponent, canActivate: [AuthGuard] },
  { path: 'pedidos', component: PedidosComponent, canActivate: [AuthGuard] },
  { path: 'admin/productos/nuevo', component: ProductoFormComponent, canActivate: [AdminGuard] },
  { path: 'admin/productos/editar/:id', component: ProductoFormComponent, canActivate: [AdminGuard] },
  { path: 'admin/reportes', component: ReportesComponent, canActivate: [AdminGuard] },
  { path: '', redirectTo: '/productos', pathMatch: 'full' },
  { path: '**', redirectTo: '/productos' }
];

@NgModule({
  imports: [RouterModule.forRoot(routes)],
  exports: [RouterModule]
})
export class AppRoutingModule { }