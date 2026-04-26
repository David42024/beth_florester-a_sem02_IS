import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { BehaviorSubject, Observable, tap } from 'rxjs';
import { environment } from 'src/environments/environment';
import { MatSnackBar } from '@angular/material/snack-bar';
import { Producto } from '../shared/models/producto.model';

export interface CarritoItem {
  id: number;
  producto_id: number;
  cantidad: number;
  producto: Producto;
}

@Injectable({ providedIn: 'root' })
export class CartService {
  private baseUrl = environment.apiUrl;
  private cartItemsSubject = new BehaviorSubject<CarritoItem[]>([]);
  private cartCountSubject = new BehaviorSubject<number>(0);

  cartItems$ = this.cartItemsSubject.asObservable();
  cartCount$ = this.cartCountSubject.asObservable();

  constructor(private http: HttpClient, public snackBar: MatSnackBar) {
    this.cargarCarrito();
  }

  cargarCarrito(): void {
    this.http.get<CarritoItem[]>(`${this.baseUrl}/carrito/`).subscribe({
      next: (items) => {
        this.cartItemsSubject.next(items);
        this.cartCountSubject.next(items.length);
      },
      error: (err) => console.error('Error al cargar carrito', err)
    });
  }

  agregarAlCarrito(producto: Producto, cantidad: number = 1): void {
    if (producto.stock < cantidad) {
      this.snackBar.open('Lo sentimos, no hay stock suficiente 🌸', 'Cerrar', { duration: 3000 });
      return;
    }

    this.http.post(`${this.baseUrl}/carrito/agregar`, { producto_id: producto.id, cantidad }).subscribe({
      next: () => {
        this.cargarCarrito();
        this.snackBar.open('¡Producto añadido al carrito! 🌿', 'Cerrar', { duration: 2000 });
      },
      error: (err) => {
        const msg = err.error?.detail || 'Error al agregar al carrito';
        this.snackBar.open(msg, 'Cerrar', { duration: 3000 });
      }
    });
  }

  actualizarCantidad(itemId: number, cantidad: number): void {
    this.http.patch(`${this.baseUrl}/carrito/${itemId}`, { cantidad }).subscribe({
      next: () => {
        this.cargarCarrito();
        this.snackBar.open('Cantidad actualizada ✨', 'Cerrar', { duration: 2000 });
      },
      error: (err) => {
        const msg = err.error?.detail || 'Error al actualizar cantidad';
        this.snackBar.open(`❌ ${msg}`, 'Cerrar', { duration: 3000 });
        this.cargarCarrito(); // Recargar para sincronizar estado
      }
    });
  }

  eliminarDelCarrito(itemId: number): void {
    this.http.delete(`${this.baseUrl}/carrito/eliminar/${itemId}`).subscribe({
      next: () => {
        this.cargarCarrito();
        this.snackBar.open('Producto eliminado 🗑️', 'Cerrar', { duration: 2000 });
      },
      error: (err) => this.snackBar.open('Error al eliminar producto', 'Cerrar', { duration: 3000 })
    });
  }

  vaciarCarritoLocal(): void {
    this.cartItemsSubject.next([]);
    this.cartCountSubject.next(0);
  }

  checkout(datos: any): Observable<any> {
    return this.http.post(`${this.baseUrl}/carrito/checkout`, datos).pipe(
      tap(() => {
        this.vaciarCarritoLocal();
      })
    );
  }

  get total(): number {
    return this.cartItemsSubject.value.reduce((acc, item) => acc + (item.producto.precio * item.cantidad), 0);
  }
}
