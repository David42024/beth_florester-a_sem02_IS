import { BrowserModule } from '@angular/platform-browser';
import { NgModule } from '@angular/core';
import { HttpClientModule, HTTP_INTERCEPTORS } from '@angular/common/http';
import { BrowserAnimationsModule } from '@angular/platform-browser/animations';
import { ReactiveFormsModule } from '@angular/forms';  // Si usas formularios reactivos

import { MaterialModule } from './material.module';
import { AppRoutingModule } from './app-routing.module';
import { AppComponent } from './app.component';
import { SharedModule } from './shared/shared.module';
import { CoreModule } from './core/core.module';

import { LoginComponent } from './features/auth/login/login.component';
import { RegisterComponent } from './features/auth/register/register.component';
import { ProductoListComponent } from './features/productos/producto-list/producto-list.component';
import { ProductoFormComponent } from './features/productos/producto-form/producto-form.component';
import { CarritoComponent } from './features/carrito/carrito.component';
import { PedidosComponent } from './features/pedidos/pedidos.component';
import { ReportesComponent } from './features/admin/reportes/reportes.component';
import { CheckoutComponent } from './features/checkout/checkout.component';

@NgModule({
  declarations: [
    AppComponent,
    LoginComponent,
    RegisterComponent,
    ProductoListComponent,
    ProductoFormComponent,
    CarritoComponent,
    PedidosComponent,
    ReportesComponent,
    CheckoutComponent
  ],
  imports: [
    BrowserModule,
    AppRoutingModule,
    HttpClientModule,
    BrowserAnimationsModule,
    ReactiveFormsModule,    // formularios reactivos
    MaterialModule,         // <-- todos los módulos de Material
    SharedModule,           // <-- pipes, CommonModule, FormsModule
    CoreModule              // servicios singleton
  ],
  providers: [
    // El interceptor JWT ya lo provee CoreModule
  ],
  bootstrap: [AppComponent]
})
export class AppModule { }