from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from .. import auth, crud, database, models, schemas


router = APIRouter(prefix="/productos", tags=["productos"])


@router.get("/")
def listar_productos(
	skip: int = 0,
	limit: int = Query(default=100, ge=1, le=200),
	search: Optional[str] = None,
	db: Session = Depends(database.get_db),
):
	total, productos = crud.get_productos(db, skip=skip, limit=limit, search=search)
	return {"total": total, "productos": productos}


@router.get("/categorias")
def listar_categorias(db: Session = Depends(database.get_db)):
	return db.query(models.Categoria).all()


@router.post("/", response_model=schemas.ProductoResponse, status_code=201)
def crear_producto(
	producto: schemas.ProductoCreate,
	db: Session = Depends(database.get_db),
	current_user: models.Usuario = Depends(auth.get_admin_user),
):
	return crud.create_producto(db, producto)


@router.put("/{producto_id}", response_model=schemas.ProductoResponse)
def actualizar_producto(
	producto_id: int,
	updates: schemas.ProductoUpdate,
	db: Session = Depends(database.get_db),
	current_user: models.Usuario = Depends(auth.get_admin_user),
):
	return crud.update_producto(db, producto_id, updates)


@router.delete("/{producto_id}")
def eliminar_producto(
	producto_id: int,
	db: Session = Depends(database.get_db),
	current_user: models.Usuario = Depends(auth.get_admin_user),
):
	return crud.delete_producto(db, producto_id)
