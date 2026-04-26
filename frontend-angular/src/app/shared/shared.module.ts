import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { SolesPipe } from './pipes/soles.pipe';
import { SuccessDialogComponent } from './components/success-dialog/success-dialog.component';
import { MatDialogModule } from '@angular/material/dialog';
import { MatButtonModule } from '@angular/material/button';

@NgModule({
  declarations: [SolesPipe, SuccessDialogComponent],
  imports: [CommonModule, FormsModule, MatDialogModule, MatButtonModule],
  exports: [SolesPipe, CommonModule, FormsModule, SuccessDialogComponent]  // <-- reexporta módulos comunes
})
export class SharedModule { }