import { Component, OnInit, ViewChild } from '@angular/core';
import { MatPaginator } from '@angular/material/paginator';
import { ApiService } from '../../../core/api.service';
import { Producto } from '../../../shared/models/producto.model';
import { AuthService } from '../../../core/auth/auth.service';
import { CartService } from '../../../core/cart.service';

@Component({
  selector: 'app-producto-list',
  standalone: false,
  templateUrl: './producto-list.component.html',
  styleUrls: ['./producto-list.component.css']
})
export class ProductoListComponent implements OnInit {
  productos: Producto[] = [];
  total: number = 0;
  pageSize = 10;
  searchQuery = '';
  displayedColumns: string[] = ['sku', 'nombre', 'precio', 'stock', 'acciones'];

  @ViewChild(MatPaginator) paginator!: MatPaginator;

  constructor(
    private api: ApiService,
    public auth: AuthService,
    private cart: CartService
  ) {}

  ngOnInit(): void {
    this.cargarProductos();
  }

  cargarProductos(pageIndex: number = 0): void {
    const skip = pageIndex * this.pageSize;
    this.api.getProductos(skip, this.pageSize, this.searchQuery).subscribe({
      next: (res) => {
        this.productos = res.productos;
        this.total = res.total;
      },
      error: (err) => console.error(err)
    });
  }

  onPageChange(event: any): void {
    this.cargarProductos(event.pageIndex);
  }

  onSearch(): void {
    if (this.paginator) this.paginator.firstPage();
    this.cargarProductos(0);
  }

  agregarAlCarrito(producto: Producto): void {
    if (!this.auth.isLoggedIn()) {
      alert('Debes iniciar sesión para comprar 🌸');
      return;
    }
    this.cart.agregarAlCarrito(producto);
  }
}