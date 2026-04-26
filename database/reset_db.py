from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv(dotenv_path='../backend/.env')
engine = create_engine(os.getenv("DATABASE_URL"))

with engine.connect() as conn:
    conn.execute(text("TRUNCATE detalle_pedido, pedidos, carrito, productos, usuarios, categorias CASCADE"))
    conn.commit()
    print("✅ Tablas truncadas correctamente.")