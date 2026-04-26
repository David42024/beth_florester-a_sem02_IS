import { Component } from '@angular/core';
import { FormBuilder, FormGroup } from '@angular/forms';
import { ApiService } from '../../../core/api.service';
import { saveAs } from 'file-saver';

@Component({
  selector: 'app-reportes',
  standalone: false,
  templateUrl: './reportes.component.html',
  styleUrls: ['./reportes.component.css']
})
export class ReportesComponent {
  dateForm: FormGroup;

  constructor(private fb: FormBuilder, private api: ApiService) {
    this.dateForm = this.fb.group({
      inicio: [''],
      fin: ['']
    });
  }

  generarOperacional(): void {
    const { inicio, fin } = this.dateForm.value;
    if (!inicio || !fin) {
      alert('Selecciona ambas fechas');
      return;
    }
    this.api.descargarReporteOperacional(inicio, fin).subscribe({
      next: (blob) => saveAs(blob, 'reporte_operacional.pdf'),
      error: (err) => console.error(err)
    });
  }

  generarGestion(): void {
    this.api.descargarReporteGestion().subscribe({
      next: (blob) => saveAs(blob, 'reporte_gestion.pdf'),
      error: (err) => console.error(err)
    });
  }
}