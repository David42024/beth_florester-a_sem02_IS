import { Component, OnInit } from '@angular/core';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { MatSnackBar } from '@angular/material/snack-bar';
import { MatDialog } from '@angular/material/dialog';
import { CartService, CarritoItem } from '../../core/cart.service';
import { SuccessDialogComponent } from '../../shared/components/success-dialog/success-dialog.component';

@Component({
  selector: 'app-checkout',
  standalone: false,
  templateUrl: './checkout.component.html',
  styleUrls: ['./checkout.component.css']
})
export class CheckoutComponent implements OnInit {
  checkoutForm: FormGroup;
  items: CarritoItem[] = [];
  procesando = false;

  constructor(
    private fb: FormBuilder,
    public cart: CartService,
    private router: Router,
    private snackBar: MatSnackBar,
    private dialog: MatDialog
  ) {
    this.checkoutForm = this.fb.group({
      nombreCompleto: ['', [Validators.required, Validators.minLength(5)]],
      direccion: ['', [Validators.required, Validators.minLength(10)]],
      telefono: ['', [Validators.required, Validators.pattern('^[0-9]{9}$')]],
      metodoPago: ['tarjeta', Validators.required]
    });
  }

  ngOnInit(): void {
    this.cart.cartItems$.subscribe(items => {
      this.items = items;
      if (items.length === 0 && !this.procesando) {
        this.router.navigate(['/carrito']);
      }
    });
  }

  confirmarPedido(): void {
    if (this.checkoutForm.invalid) {
      this.snackBar.open('Por favor, completa el formulario correctamente 🌸', 'Cerrar', { duration: 3000 });
      return;
    }

    this.procesando = true;
    const datosPedido = this.checkoutForm.value;

    this.cart.checkout(datosPedido).subscribe({
      next: (response: any) => {
        this.procesando = false;
        const dialogRef = this.dialog.open(SuccessDialogComponent, {
          width: '400px',
          disableClose: true,
          data: { pedidoId: response.pedido_id }
        });

        dialogRef.afterClosed().subscribe(() => {
          this.router.navigate(['/productos']);
        });
      },
      error: (err) => {
        this.procesando = false;
        const msg = err.error?.detail || 'Error al procesar el pedido. Intenta de nuevo.';
        this.snackBar.open(`❌ ${msg}`, 'Cerrar', { duration: 4000 });
      }
    });
  }
}
