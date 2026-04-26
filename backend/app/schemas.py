from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List
from datetime import datetime
from decimal import Decimal

# Usuarios
class UsuarioCreate(BaseModel):
    email: EmailStr
    password: str
    nombre: str

class UsuarioLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class UsuarioResponse(BaseModel):
    id: int
    email: str
    nombre: str
    rol: str
    fecha_registro: datetime
    class Config:
        from_attributes = True

# Productos
class ProductoBase(BaseModel):
    sku: str
    nombre: str
    descripcion: Optional[str] = None
    categoria_id: int
    precio_venta: float
    precio_compra: float
    stock: int = 0
    stock_minimo: int = 0
    imagen_url: Optional[str] = None

class ProductoCreate(ProductoBase):
    pass

class ProductoUpdate(BaseModel):
    sku: Optional[str] = None
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    categoria_id: Optional[int] = None
    precio_venta: Optional[float] = None
    precio_compra: Optional[float] = None
    stock: Optional[int] = None
    stock_minimo: Optional[int] = None
    imagen_url: Optional[str] = None

class ProductoResponse(ProductoBase):
    id: int
    precio: float # Para mantener compatibilidad con el frontend actual
    estado: int
    creado_en: datetime
    actualizado_en: Optional[datetime]
    class Config:
        from_attributes = True

# Carrito
class CarritoItemCreate(BaseModel):
    producto_id: int
    cantidad: int

class CarritoItemUpdate(BaseModel):
    cantidad: int

class CarritoItemResponse(BaseModel):
    id: int
    producto: ProductoResponse
    cantidad: int
    class Config:
        from_attributes = True

# Pedidos
class CheckoutCreate(BaseModel):
    nombreCompleto: str
    direccion: str
    telefono: str
    metodoPago: str

class PedidoResponse(BaseModel):
    id: int
    total: float
    estado: str
    fecha_pedido: datetime
    nombre_entrega: Optional[str] = None
    direccion_entrega: Optional[str] = None
    metodo_pago: Optional[str] = None
    detalles: List["DetallePedidoResponse"] = []
    class Config:
        from_attributes = True

class DetallePedidoResponse(BaseModel):
    producto_id: int
    producto_nombre: str
    cantidad: int
    precio_unitario: float
    class Config:
        from_attributes = True

class CheckoutResponse(BaseModel):
    mensaje: str
    pedido_id: int
    pedido: PedidoResponse

# Dashboard
class KPIResponse(BaseModel):
    ventas_dia: float
    producto_top: dict  # {"nombre": str, "total_vendido": int}
    ingresos_totales: float
    pedidos_pendientes: int
    productos_activos: int
    ticket_promedio: float
    productos_bajo_stock: int