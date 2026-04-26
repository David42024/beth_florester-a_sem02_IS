import { Component, OnInit } from '@angular/core';
import { ApiService } from '../../core/api.service';
import { Pedido } from '../../shared/models/pedido.model';

@Component({
  selector: 'app-pedidos',
  standalone: false,
  templateUrl: './pedidos.component.html',
  styleUrls: ['./pedidos.component.css']
})
export class PedidosComponent implements OnInit {
  pedidos: Pedido[] = [];

  constructor(private api: ApiService) {}

  ngOnInit(): void {
    this.cargarPedidos();
  }

  cargarPedidos(): void {
    this.api.getPedidos().subscribe({
      next: (res) => this.pedidos = res,
      error: (err) => console.error(err)
    });
  }
}