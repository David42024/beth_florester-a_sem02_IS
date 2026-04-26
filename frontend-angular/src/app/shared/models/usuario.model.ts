export interface Usuario {
  id: number;
  email: string;
  nombre: string;
  rol: 'admin' | 'cliente';
}