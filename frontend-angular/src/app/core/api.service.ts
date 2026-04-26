import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from 'src/environments/environment';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private baseUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  // Productos
  getProductos(skip: number, limit: number, search?: string): Observable<{ total: number; productos: any[] }> {
    let params = new HttpParams().set('skip', skip).set('limit', limit);
    if (search) params = params.set('search', search);
    return this.http.get<any>(`${this.baseUrl}/productos/`, { params });
  }

  getProducto(id: number): Observable<any> {
    return this.http.get(`${this.baseUrl}/productos/${id}`);
  }

  crearProducto(producto: any): Observable<any> {
    return this.http.post(`${this.baseUrl}/productos/`, producto);
  }

  actualizarProducto(id: number, producto: any): Observable<any> {
    return this.http.put(`${this.baseUrl}/productos/${id}`, producto);
  }

  eliminarProducto(id: number): Observable<any> {
    return this.http.delete(`${this.baseUrl}/productos/${id}`);
  }

  // Carrito
  getCarrito(): Observable<any[]> {
    return this.http.get<any[]>(`${this.baseUrl}/carrito/`);
  }

  agregarAlCarrito(item: { producto_id: number; cantidad: number }): Observable<any> {
    return this.http.post(`${this.baseUrl}/carrito/agregar`, item);
  }

  eliminarDelCarrito(itemId: number): Observable<any> {
    return this.http.delete(`${this.baseUrl}/carrito/eliminar/${itemId}`);
  }

  checkout(): Observable<any> {
    return this.http.post(`${this.baseUrl}/carrito/checkout`, {});
  }

  // Pedidos
  getPedidos(): Observable<any[]> {
    return this.http.get<any[]>(`${this.baseUrl}/pedidos/`);
  }

  // Reportes (admin)
  descargarReporteOperacional(fechaInicio: string, fechaFin: string): Observable<Blob> {
    return this.http.post(`${this.baseUrl}/reportes/operacional`,
      { fecha_inicio: fechaInicio, fecha_fin: fechaFin },
      { responseType: 'blob' }
    );
  }

  descargarReporteGestion(): Observable<Blob> {
    return this.http.post(`${this.baseUrl}/reportes/gestion`, {}, { responseType: 'blob' });
  }
}