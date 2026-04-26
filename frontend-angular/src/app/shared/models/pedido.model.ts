export interface DetallePedido {
  producto_id: number;
  producto_nombre: string;
  cantidad: number;
  precio_unitario: number;
}

export interface Pedido {
  id: number;
  total: number;
  estado: 'pendiente' | 'completado' | 'cancelado';
  fecha_pedido: string;
  detalles: DetallePedido[];
}