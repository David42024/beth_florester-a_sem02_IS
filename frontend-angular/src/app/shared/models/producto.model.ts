export interface Producto {
  id: number;
  sku: string;
  nombre: string;
  descripcion?: string;
  categoria_id: number;
  precio: number;
  stock: number;
  imagen_url?: string;
  estado: number; // 1 = activo, 0 = inactivo
}