import { Component, OnInit } from '@angular/core';
import { CartService, CarritoItem } from '../../core/cart.service';
import { Router } from '@angular/router';

@Component({
  selector: 'app-carrito',
  standalone: false,
  templateUrl: './carrito.component.html',
  styleUrls: ['./carrito.component.css']
})
export class CarritoComponent implements OnInit {
  items: CarritoItem[] = [];

  constructor(
    public cart: CartService,
    private router: Router
  ) {}

  ngOnInit(): void {
    this.cart.cartItems$.subscribe(items => this.items = items);
  }

  incrementar(item: CarritoItem): void {
    if (item.cantidad < item.producto.stock) {
      this.cart.actualizarCantidad(item.id, item.cantidad + 1);
    } else {
      this.cart.snackBar.open('Máximo stock alcanzado 🌸', 'Cerrar', { duration: 2000 });
    }
  }

  decrementar(item: CarritoItem): void {
    if (item.cantidad > 1) {
      this.cart.actualizarCantidad(item.id, item.cantidad - 1);
    }
  }

  eliminar(itemId: number): void {
    this.cart.eliminarDelCarrito(itemId);
  }

  irAlCheckout(): void {
    this.router.navigate(['/checkout']);
  }
}
