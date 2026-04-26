import { Producto } from './producto.model';

export interface CarritoItem {
  id: number;
  producto: Producto;
  cantidad: number;
}