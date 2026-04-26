import os
import sys
import bcrypt
import random
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from dotenv import load_dotenv

# Detectar si estamos en Docker o local
IS_DOCKER = os.path.exists('/.dockerenv')

if IS_DOCKER:
    # En Docker, la carpeta 'app' es la raíz del WORKDIR /app
    sys.path.insert(0, '/app')
    load_dotenv(dotenv_path='/app/.env')
else:
    # En local, el backend está un nivel arriba y luego en 'backend'
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
    load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', 'backend', '.env'))

from app.database import Base
from app.models import Categoria, Usuario, Producto, RolEnum, Pedido, DetallePedido, EstadoPedidoEnum

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL no definida en .env")

engine = create_engine(DATABASE_URL)
Base.metadata.create_all(bind=engine)

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def seed():
    with Session(engine) as session:
        # 1. Limpiar datos existentes (Opcional, pero recomendado para un seeder robusto)
        session.query(DetallePedido).delete()
        session.query(Pedido).delete()
        session.query(Producto).delete()
        session.query(Usuario).delete()
        session.query(Categoria).delete()
        session.commit()

        # 2. Categorías
        categorias_nombres = [
            ("Rosas", "Variedades de rosas premium"),
            ("Girasoles", "Girasoles frescos y brillantes"),
            ("Arreglos", "Arreglos florales para toda ocasión"),
            ("Plantas", "Plantas de interior y exterior"),
            ("Accesorios", "Complementos para tus flores"),
            ("Fertilizantes", "Cuidado y nutrición para plantas")
        ]
        categorias = [Categoria(nombre=n, descripcion=d) for n, d in categorias_nombres]
        session.add_all(categorias)
        session.flush()

        # 3. Usuarios
        admin = Usuario(
            email="admin@floreria.com",
            password_hash=hash_password("admin123"),
            nombre="Administrador",
            rol=RolEnum.admin
        )
        
        clientes = []
        for i in range(1, 6):
            c = Usuario(
                email=f"cliente{i}@floreria.com",
                password_hash=hash_password("cliente123"),
                nombre=f"Cliente Fiel {i}",
                rol=RolEnum.cliente
            )
            clientes.append(c)
        
        session.add_all([admin] + clientes)
        session.flush()

        # 4. Productos
        productos_data = [
            # Rosas
            ("ROS-001", "Ramo 24 Rosas Rojas", "Rosas", 109.90, 50, "ramo-24-rosas-rojas"),
            ("ROS-002", "Caja de 12 Rosas Blancas", "Rosas", 85.00, 30, "caja-12-rosas-blancas"),
            ("ROS-003", "Rosa Eterna Azul", "Rosas", 45.00, 15, "rosa-eterna-azul"),
            # Girasoles
            ("GIR-001", "Ramo de 6 Girasoles", "Girasoles", 65.00, 40, "ramo-6-girasoles"),
            ("GIR-002", "Girasoles en Jarrón", "Girasoles", 89.00, 20, "girasoles-en-jarron"),
            # Arreglos
            ("ARR-001", "Cesta Campestre Mixta", "Arreglos", 120.00, 25, "cesta-campestre-mixta"),
            ("ARR-002", "Corazón de Flores Variadas", "Arreglos", 150.00, 10, "corazon-flores-variadas"),
            ("ARR-003", "Box Premium Orquídeas", "Arreglos", 180.00, 8, "box-premium-orquideas"),
            # Plantas
            ("PLA-001", "Orquídea Phalaenopsis", "Plantas", 75.00, 20, "orquidea-phalaenopsis"),
            ("PLA-002", "Suculenta en Maceta", "Plantas", 25.00, 100, "suculenta-maceta"),
            ("PLA-003", "Palo de la Felicidad", "Plantas", 55.00, 12, "palo-felicidad"),
            # Accesorios
            ("ACC-001", "Tarjeta de Dedicatoria", "Accesorios", 5.00, 500, "tarjeta-dedicatoria"),
            ("ACC-002", "Globo Metálico LOVE", "Accesorios", 15.00, 100, "globo-love"),
            # Fertilizantes
            ("FER-001", "Fertilizante Universal 1L", "Fertilizantes", 35.00, 45, "fertilizante-universal"),
            ("FER-002", "Nutrientes para Rosas", "Fertilizantes", 28.00, 30, "nutrientes-rosas"),
        ]

        prods_list = []
        cat_dict = {c.nombre: c.id for c in categorias}
        
        base_url = "https://boutiquedesfleurs.pe/wp-content/uploads/2024/01/ramo_16_rosas.jpg"
        
        for sku, nombre, cat_name, precio, stock, slug in productos_data:
            p = Producto(
                sku=sku,
                nombre=nombre,
                categoria_id=cat_dict[cat_name],
                precio=precio,
                precio_venta=precio,
                precio_compra=precio * 0.7,
                stock=stock,
                stock_minimo=random.randint(5, 15),
                imagen_url=f"{base_url}",
                estado=1
            )
            prods_list.append(p)
            session.add(p)
        session.flush()

        # 5. Pedidos Históricos (50 pedidos en los últimos 60 días)
        estados = [EstadoPedidoEnum.completado, EstadoPedidoEnum.pendiente, EstadoPedidoEnum.cancelado]
        metodos = ["Tarjeta", "Transferencia", "Contra entrega"]
        
        for i in range(50):
            cliente = random.choice(clientes)
            dias_atras = random.randint(0, 60)
            fecha = datetime.now() - timedelta(days=dias_atras)
            
            # Pedidos de hoy deben ser algunos
            if i < 5:
                fecha = datetime.now()
            
            estado = random.choices(estados, weights=[70, 20, 10])[0]
            
            pedido = Pedido(
                usuario_id=cliente.id,
                total=0, # Se calculará luego
                estado=estado,
                fecha_pedido=fecha,
                nombre_entrega=cliente.nombre,
                direccion_entrega=f"Calle Falsa {random.randint(100, 999)}, Lima",
                telefono_entrega=f"9{random.randint(10000000, 99999999)}",
                metodo_pago=random.choice(metodos)
            )
            session.add(pedido)
            session.flush()
            
            # Detalles del pedido (1 a 4 productos)
            num_items = random.randint(1, 4)
            items_pedido = random.sample(prods_list, num_items)
            total_pedido = 0
            
            for p in items_pedido:
                cant = random.randint(1, 3)
                subtotal = float(p.precio) * cant
                total_pedido += subtotal
                
                detalle = DetallePedido(
                    pedido_id=pedido.id,
                    producto_id=p.id,
                    cantidad=cant,
                    precio_unitario=p.precio
                )
                session.add(detalle)
                
            pedido.total = total_pedido
        
        session.commit()
        print("Base de datos enriquecida correctamente.")
        print(f"   - {len(categorias)} Categorias creadas.")
        print(f"   - {len(clientes) + 1} Usuarios creados.")
        print(f"   - {len(prods_list)} Productos creados.")
        print("   - 50 Pedidos historicos generados.")
        print("\nAcceso Admin: admin@floreria.com / admin123")

if __name__ == "__main__":
    seed()
