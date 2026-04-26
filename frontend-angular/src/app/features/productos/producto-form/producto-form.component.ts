import { Component, OnInit } from '@angular/core';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { ApiService } from '../../../core/api.service';

@Component({
  selector: 'app-producto-form',
  standalone: false,
  templateUrl: './producto-form.component.html',
  styleUrls: ['./producto-form.component.css']
})
export class ProductoFormComponent implements OnInit {
  form: FormGroup;
  editId: number | null = null;
  categorias: any[] = []; // Idealmente se cargarían de un endpoint

  constructor(
    private fb: FormBuilder,
    private api: ApiService,
    private route: ActivatedRoute,
    private router: Router
  ) {
    this.form = this.fb.group({
      sku: ['', [Validators.required, Validators.minLength(3)]],
      nombre: ['', Validators.required],
      descripcion: [''],
      categoria_id: [null, Validators.required],
      precio: [0, [Validators.required, Validators.min(0.01)]],
      stock: [0, [Validators.required, Validators.min(0)]],
      imagen_url: ['']
    });
  }

  ngOnInit(): void {
    this.editId = Number(this.route.snapshot.paramMap.get('id'));
    // Cargar categorías (ejemplo simplificado)
    this.categorias = [
      { id: 1, nombre: 'Rosas' },
      { id: 2, nombre: 'Girasoles' },
      { id: 3, nombre: 'Follaje' }
    ];

    if (this.editId) {
      this.api.getProducto(this.editId).subscribe(producto => {
        this.form.patchValue(producto);
      });
    }
  }

  guardar(): void {
    if (this.form.invalid) return;
    const producto = this.form.value;
    if (this.editId) {
      this.api.actualizarProducto(this.editId, producto).subscribe(() => {
        this.router.navigate(['/productos']);
      });
    } else {
      this.api.crearProducto(producto).subscribe(() => {
        this.router.navigate(['/productos']);
      });
    }
  }
}