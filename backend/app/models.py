from sqlalchemy import Column, Integer, String, Text, Numeric, SmallInteger, ForeignKey, DateTime, Enum, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base
import enum

class RolEnum(str, enum.Enum):
    admin = "admin"
    cliente = "cliente"

class EstadoPedidoEnum(str, enum.Enum):
    pendiente = "pendiente"
    completado = "completado"
    cancelado = "cancelado"

class Categoria(Base):
    __tablename__ = "categorias"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    descripcion = Column(Text)

    productos = relationship("Producto", back_populates="categoria")

class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    nombre = Column(String(100), nullable=False)
    rol = Column(Enum(RolEnum, name="rol_enum"), nullable=False, default=RolEnum.cliente)
    fecha_registro = Column(DateTime, server_default=func.now())

    carrito = relationship("Carrito", back_populates="usuario")
    pedidos = relationship("Pedido", back_populates="usuario")

class Producto(Base):
    __tablename__ = "productos"
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, index=True, nullable=False)
    nombre = Column(String(100), nullable=False)
    descripcion = Column(Text)
    categoria_id = Column(Integer, ForeignKey("categorias.id"))
    precio = Column(Numeric(10,2), nullable=False) # Se mantiene por compatibilidad inicial
    precio_venta = Column(Numeric(10,2), nullable=False)
    precio_compra = Column(Numeric(10,2), nullable=False)
    stock = Column(Integer, nullable=False, default=0)
    stock_minimo = Column(Integer, nullable=False, default=0)
    imagen_url = Column(String(500))
    estado = Column(SmallInteger, default=1)
    creado_en = Column(DateTime, server_default=func.now())
    actualizado_en = Column(DateTime, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        CheckConstraint('stock_minimo >= 0', name='check_stock_minimo_positivo'),
        CheckConstraint('precio_venta > 0', name='check_precio_venta_positivo'),
        CheckConstraint('precio_compra > 0', name='check_precio_compra_positivo'),
        CheckConstraint('precio_venta > precio_compra', name='check_margen_positivo'),
    )

    categoria = relationship("Categoria", back_populates="productos")
    items_carrito = relationship("Carrito", back_populates="producto")
    detalles = relationship("DetallePedido", back_populates="producto")

class Carrito(Base):
    __tablename__ = "carrito"
    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"))
    producto_id = Column(Integer, ForeignKey("productos.id"))
    cantidad = Column(Integer, nullable=False)
    __table_args__ = (UniqueConstraint("usuario_id", "producto_id", name="carrito_unico"),)

    usuario = relationship("Usuario", back_populates="carrito")
    producto = relationship("Producto", back_populates="items_carrito")

class Pedido(Base):
    __tablename__ = "pedidos"
    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))
    total = Column(Numeric(10,2), nullable=False)
    estado = Column(Enum(EstadoPedidoEnum, name="estado_pedido_enum"), nullable=False, default=EstadoPedidoEnum.pendiente)
    fecha_pedido = Column(DateTime, server_default=func.now())
    
    # Nuevos campos para checkout
    nombre_entrega = Column(String(150))
    direccion_entrega = Column(String(255))
    telefono_entrega = Column(String(20))
    metodo_pago = Column(String(50))

    usuario = relationship("Usuario", back_populates="pedidos")
    detalles = relationship("DetallePedido", back_populates="pedido")

class DetallePedido(Base):
    __tablename__ = "detalle_pedido"
    id = Column(Integer, primary_key=True, index=True)
    pedido_id = Column(Integer, ForeignKey("pedidos.id", ondelete="CASCADE"))
    producto_id = Column(Integer, ForeignKey("productos.id"))
    cantidad = Column(Integer, nullable=False)
    precio_unitario = Column(Numeric(10,2), nullable=False)

    pedido = relationship("Pedido", back_populates="detalles")
    producto = relationship("Producto", back_populates="detalles")

    @property
    def producto_nombre(self):
        return self.producto.nombre if self.producto else "Producto eliminado"