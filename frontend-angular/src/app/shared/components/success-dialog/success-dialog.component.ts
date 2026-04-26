import { Component, Inject } from '@angular/core';
import { MAT_DIALOG_DATA, MatDialogRef } from '@angular/material/dialog';

@Component({
  selector: 'app-success-dialog',
  standalone: false,
  template: `
    <div class="dialog-container">
      <div class="success-icon">🌿</div>
      <h1 mat-dialog-title>¡Pedido Confirmado!</h1>
      <div mat-dialog-content>
        <p>Tu pedido ha sido procesado con éxito.</p>
        <div class="order-number-box">
          <span class="label">Número de Pedido</span>
          <span class="value">#{{ data.pedidoId }}</span>
        </div>
        <p class="message">Gracias por confiar en Bhet Florestería. Pronto recibirás un correo con los detalles.</p>
      </div>
      <div mat-dialog-actions align="center">
        <button mat-raised-button color="primary" (click)="onClose()">
          Volver al Catálogo
        </button>
      </div>
    </div>
  `,
  styles: [`
    .dialog-container {
      padding: 20px;
      text-align: center;
      background: white;
    }
    .success-icon {
      font-size: 4rem;
      margin-bottom: 10px;
    }
    h1 {
      color: var(--primary-green);
      font-family: 'Poppins', sans-serif;
      font-weight: 600;
      margin-bottom: 20px;
    }
    .order-number-box {
      background: #f1f3f1;
      border: 1px dashed var(--primary-green);
      padding: 15px;
      border-radius: 8px;
      margin: 20px 0;
      display: flex;
      flex-direction: column;
      gap: 5px;
    }
    .label {
      font-size: 0.85rem;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 1px;
    }
    .value {
      font-size: 1.5rem;
      font-weight: 700;
      color: var(--primary-green);
    }
    .message {
      font-size: 0.95rem;
      color: var(--text-main);
      margin-bottom: 20px;
    }
    button {
      padding: 0 30px;
      height: 45px;
      border-radius: 25px;
    }
  `]
})
export class SuccessDialogComponent {
  constructor(
    public dialogRef: MatDialogRef<SuccessDialogComponent>,
    @Inject(MAT_DIALOG_DATA) public data: { pedidoId: number }
  ) {}

  onClose(): void {
    this.dialogRef.close();
  }
}
