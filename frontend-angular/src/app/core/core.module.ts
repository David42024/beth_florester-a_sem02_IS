import { NgModule, Optional, SkipSelf } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HTTP_INTERCEPTORS } from '@angular/common/http';

import { AuthService } from './auth/auth.service';
import { JwtInterceptor } from './auth/jwt.interceptor';
import { AuthGuard, AdminGuard } from './auth/auth.guard';
import { ApiService } from './api.service';

@NgModule({
  imports: [CommonModule],
  providers: [
    AuthService,
    ApiService,
    AuthGuard,
    AdminGuard,
    // Registrar el interceptor JWT a nivel global
    { provide: HTTP_INTERCEPTORS, useClass: JwtInterceptor, multi: true }
  ]
})
export class CoreModule {
  constructor(@Optional() @SkipSelf() parentModule: CoreModule) {
    // Previene que el módulo se importe más de una vez
    if (parentModule) {
      throw new Error(
        'CoreModule ya fue cargado. Solo debe importarse en AppModule.'
      );
    }
  }
}