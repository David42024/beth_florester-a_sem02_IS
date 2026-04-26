import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.database import Base
from backend.app import models
from sqlalchemy.exc import IntegrityError, CheckViolationError
import os

# Configuración de base de datos de prueba (SQLite para tests rápidos)
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_db.sqlite"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

def test_stock_minimo_positivo(db):
    # Intentar crear producto con stock_minimo negativo
    p = models.Producto(
        sku="TEST-001",
        nombre="Test",
        precio=10,
        precio_venta=10,
        precio_compra=5,
        stock=10,
        stock_minimo=-1
    )
    db.add(p)
    with pytest.raises((IntegrityError, CheckViolationError)):
        db.commit()

def test_precio_venta_positivo(db):
    p = models.Producto(
        sku="TEST-002",
        nombre="Test",
        precio=0,
        precio_venta=0,
        precio_compra=5,
        stock=10,
        stock_minimo=0
    )
    db.add(p)
    with pytest.raises((IntegrityError, CheckViolationError)):
        db.commit()

def test_precio_compra_positivo(db):
    p = models.Producto(
        sku="TEST-003",
        nombre="Test",
        precio=10,
        precio_venta=10,
        precio_compra=0,
        stock=10,
        stock_minimo=0
    )
    db.add(p)
    with pytest.raises((IntegrityError, CheckViolationError)):
        db.commit()

def test_margen_positivo(db):
    # precio_venta debe ser mayor que precio_compra
    p = models.Producto(
        sku="TEST-004",
        nombre="Test",
        precio=5,
        precio_venta=5,
        precio_compra=10,
        stock=10,
        stock_minimo=0
    )
    db.add(p)
    with pytest.raises((IntegrityError, CheckViolationError)):
        db.commit()

def test_producto_valido(db):
    p = models.Producto(
        sku="TEST-OK",
        nombre="Test Valido",
        precio=20,
        precio_venta=20,
        precio_compra=10,
        stock=10,
        stock_minimo=5
    )
    db.add(p)
    db.commit()
    assert p.id is not None
