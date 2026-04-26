from sqlalchemy.orm import Session
from sqlalchemy import func
from . import models, schemas
from .auth import get_password_hash          # ← Agregado
from fastapi import HTTPException, status
from datetime import date
from typing import Optional

# --- Usuarios ---
def get_user_by_email(db: Session, email: str):
    return db.query(models.Usuario).filter(models.Usuario.email == email).first()

def create_user(db: Session, user: schemas.UsuarioCreate):
    existing = get_user_by_email(db, user.email)
    if existing:
        raise HTTPException(status_code=409, detail="El email ya está registrado")
    hashed = get_password_hash(user.password)
    db_user = models.Usuario(email=user.email, password_hash=hashed, nombre=user.nombre)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# --- Productos ---
def get_productos(db: Session, skip: int = 0, limit: int = 100, search: Optional[str] = None):
    query = db.query(models.Producto).filter(models.Producto.estado == 1)
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (models.Producto.nombre.ilike(search_term)) |
            (models.Producto.sku.ilike(search_term)) |
            (models.Producto.descripcion.ilike(search_term))
        )
    total = query.count()
    productos = query.order_by(models.Producto.id.desc()).offset(skip).limit(limit).all()
    return total, productos

def get_producto_by_sku(db: Session, sku: str):           # ← Función ya existía pero se usaba
    return db.query(models.Producto).filter(models.Producto.sku == sku).first()

def create_producto(db: Session, producto: schemas.ProductoCreate):
    db_producto = models.Producto(
        sku=producto.sku,
        nombre=producto.nombre,
        descripcion=producto.descripcion,
        categoria_id=producto.categoria_id,
        precio=producto.precio_venta, # Compatibilidad
        precio_venta=producto.precio_venta,
        precio_compra=producto.precio_compra,
        stock=producto.stock,
        stock_minimo=producto.stock_minimo,
        imagen_url=producto.imagen_url,
        estado=1
    )
    db.add(db_producto)
    db.commit()
    db.refresh(db_producto)
    return db_producto

def update_producto(db: Session, producto_id: int, producto: schemas.ProductoUpdate):
    db_producto = db.query(models.Producto).filter(models.Producto.id == producto_id).first()
    if db_producto:
        update_data = producto.dict(exclude_unset=True)
        if 'precio_venta' in update_data:
            update_data['precio'] = update_data['precio_venta'] # Compatibilidad
        for key, value in update_data.items():
            setattr(db_producto, key, value)
        db.commit()
        db.refresh(db_producto)
    return db_producto

def delete_producto(db: Session, producto_id: int):
    db_producto = db.query(models.Producto).filter(models.Producto.id == producto_id, models.Producto.estado == 1).first()
    if not db_producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    db_producto.estado = 0
    db.commit()
    return {"mensaje": "Producto desactivado"}

# --- Carrito ---
def get_carrito(db: Session, user: models.Usuario):
    items = db.query(models.Carrito).filter(models.Carrito.usuario_id == user.id).all()
    return items

def add_to_carrito(db: Session, user: models.Usuario, item: schemas.CarritoItemCreate):
    producto = db.query(models.Producto).filter(models.Producto.id == item.producto_id, models.Producto.estado == 1).first()
    if not producto:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    if producto.stock < item.cantidad:
        raise HTTPException(status_code=400, detail="Stock insuficiente")
    existing = db.query(models.Carrito).filter(
        models.Carrito.usuario_id == user.id,
        models.Carrito.producto_id == item.producto_id
    ).first()
    if existing:
        existing.cantidad += item.cantidad
    else:
        new_item = models.Carrito(usuario_id=user.id, producto_id=item.producto_id, cantidad=item.cantidad)
        db.add(new_item)
    db.commit()
    return {"mensaje": "Producto agregado al carrito"}

def remove_from_carrito(db: Session, user: models.Usuario, item_id: int):
    item = db.query(models.Carrito).filter(models.Carrito.id == item_id, models.Carrito.usuario_id == user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Ítem no encontrado")
    db.delete(item)
    db.commit()
    return {"mensaje": "Ítem eliminado del carrito"}

def update_carrito_item(db: Session, user: models.Usuario, item_id: int, cantidad: int):
    if cantidad < 1:
        return remove_from_carrito(db, user, item_id)
    
    item = db.query(models.Carrito).filter(models.Carrito.id == item_id, models.Carrito.usuario_id == user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Ítem no encontrado")
    
    producto = item.producto
    if producto.stock < cantidad:
        raise HTTPException(status_code=400, detail="Stock insuficiente")
    
    item.cantidad = cantidad
    db.commit()
    db.refresh(item)
    return item

def checkout(db: Session, user: models.Usuario, data: schemas.CheckoutCreate):
    items = db.query(models.Carrito).filter(models.Carrito.usuario_id == user.id).all()
    if not items:
        raise HTTPException(status_code=400, detail="Carrito vacío")
    
    # Verificar stock
    for item in items:
        prod = item.producto
        if prod.stock < item.cantidad:
            raise HTTPException(status_code=400, detail=f"Stock insuficiente para {prod.nombre}")
            
    total = sum(item.producto.precio * item.cantidad for item in items)
    
    pedido = models.Pedido(
        usuario_id=user.id, 
        total=total, 
        estado="pendiente",
        nombre_entrega=data.nombreCompleto,
        direccion_entrega=data.direccion,
        telefono_entrega=data.telefono,
        metodo_pago=data.metodoPago
    )
    db.add(pedido)
    db.flush()
    for item in items:
        prod = item.producto
        prod.stock -= item.cantidad
        detalle = models.DetallePedido(
            pedido_id=pedido.id,
            producto_id=item.producto_id,
            cantidad=item.cantidad,
            precio_unitario=prod.precio
        )
        db.add(detalle)
        db.delete(item)
    db.commit()
    return pedido

# --- Pedidos ---
def get_pedidos(db: Session, user: models.Usuario):
    return db.query(models.Pedido).filter(models.Pedido.usuario_id == user.id).order_by(models.Pedido.fecha_pedido.desc()).all()

# --- Dashboard KPIs ---
def get_kpis(db: Session):
    hoy = date.today()
    
    # Ventas del día
    ventas_dia = db.query(func.coalesce(func.sum(models.Pedido.total), 0)).filter(
        func.date(models.Pedido.fecha_pedido) == hoy,
        models.Pedido.estado != "cancelado"
    ).scalar()
    
    # Ingresos totales
    ingresos_totales = db.query(func.coalesce(func.sum(models.Pedido.total), 0)).filter(
        models.Pedido.estado == "completado"
    ).scalar()
    
    # Producto estrella
    prod_top = db.query(
        models.Producto.nombre,
        func.sum(models.DetallePedido.cantidad).label("total_vendido")
    ).join(models.DetallePedido).join(models.Pedido).filter(
        models.Pedido.estado != "cancelado"
    ).group_by(models.Producto.nombre).order_by(func.sum(models.DetallePedido.cantidad).desc()).first()
    
    if prod_top:
        top = {"nombre": prod_top[0], "total_vendido": int(prod_top[1])}
    else:
        top = {"nombre": "-", "total_vendido": 0}
        
    # Pedidos pendientes
    pedidos_pendientes = db.query(models.Pedido).filter(models.Pedido.estado == "pendiente").count()
    
    # Productos activos
    productos_activos = db.query(models.Producto).filter(models.Producto.estado == 1).count()
    
    # Ticket promedio
    total_pedidos = db.query(models.Pedido).filter(models.Pedido.estado != "cancelado").count()
    total_ventas_hist = db.query(func.coalesce(func.sum(models.Pedido.total), 0)).filter(
        models.Pedido.estado != "cancelado"
    ).scalar()
    ticket_promedio = float(total_ventas_hist) / total_pedidos if total_pedidos > 0 else 0
    
    # Productos bajo stock (ej. < 10 unidades)
    productos_bajo_stock = db.query(models.Producto).filter(
        models.Producto.estado == 1,
        models.Producto.stock < 10
    ).count()

    return schemas.KPIResponse(
        ventas_dia=float(ventas_dia),
        producto_top=top,
        ingresos_totales=float(ingresos_totales),
        pedidos_pendientes=pedidos_pendientes,
        productos_activos=productos_activos,
        ticket_promedio=ticket_promedio,
        productos_bajo_stock=productos_bajo_stock
    )