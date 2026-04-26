import os
import psycopg2
from dotenv import load_dotenv

# Cargar variables de entorno desde el archivo .env del backend
backend_env = os.path.join(os.path.dirname(__file__), "backend", ".env")
load_dotenv(backend_env)

DATABASE_URL = os.getenv("DATABASE_URL")

def migrate():
    print(f"Iniciando migración en PostgreSQL...")
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()

        # 1. Agregar nuevas columnas
        print("Agregando columnas a la tabla productos...")
        
        # Agregar precio_venta
        try:
            cursor.execute("ALTER TABLE productos ADD COLUMN precio_venta DECIMAL(10,2) NOT NULL DEFAULT 0")
        except psycopg2.errors.DuplicateColumn:
            conn.rollback()
            print("Columna precio_venta ya existe.")
        else:
            conn.commit()

        # Agregar precio_compra
        try:
            cursor.execute("ALTER TABLE productos ADD COLUMN precio_compra DECIMAL(10,2) NOT NULL DEFAULT 0")
        except psycopg2.errors.DuplicateColumn:
            conn.rollback()
            print("Columna precio_compra ya existe.")
        else:
            conn.commit()

        # Agregar stock_minimo
        try:
            cursor.execute("ALTER TABLE productos ADD COLUMN stock_minimo INT NOT NULL DEFAULT 0")
        except psycopg2.errors.DuplicateColumn:
            conn.rollback()
            print("Columna stock_minimo ya existe.")
        else:
            conn.commit()

        # 2. Actualizar datos existentes
        print("Actualizando datos existentes...")
        # Asumimos precio_venta = precio (columna original) y precio_compra = precio * 0.7 para no perder datos coherentes
        cursor.execute("UPDATE productos SET precio_venta = precio WHERE precio_venta = 0")
        cursor.execute("UPDATE productos SET precio_compra = precio * 0.7 WHERE precio_compra = 0")
        conn.commit()

        # 3. Agregar CHECK constraints
        print("Agregando CHECK constraints...")
        constraints = [
            ("check_stock_minimo_positivo", "stock_minimo >= 0"),
            ("check_precio_venta_positivo", "precio_venta > 0"),
            ("check_precio_compra_positivo", "precio_compra > 0"),
            ("check_margen_positivo", "precio_venta > precio_compra")
        ]

        for name, condition in constraints:
            try:
                cursor.execute(f"ALTER TABLE productos ADD CONSTRAINT {name} CHECK ({condition})")
                print(f"Constraint {name} agregada.")
            except psycopg2.errors.DuplicateObject:
                conn.rollback()
                print(f"Constraint {name} ya existe.")
            else:
                conn.commit()

        print("Migración completada exitosamente.")
    except Exception as e:
        print(f"Error durante la migración: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    migrate()
