from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import crud, schemas, database, auth, models
from typing import List

router = APIRouter(prefix="/carrito", tags=["carrito"])

@router.get("/", response_model=List[schemas.CarritoItemResponse])
def ver_carrito(db: Session = Depends(database.get_db),
                current_user: models.Usuario = Depends(auth.get_current_user)):
    return crud.get_carrito(db, current_user)

@router.post("/agregar")
def agregar_al_carrito(item: schemas.CarritoItemCreate,
                       db: Session = Depends(database.get_db),
                       current_user: models.Usuario = Depends(auth.get_current_user)):
    return crud.add_to_carrito(db, current_user, item)

@router.delete("/eliminar/{item_id}")
def eliminar_del_carrito(item_id: int,
                         db: Session = Depends(database.get_db),
                         current_user: models.Usuario = Depends(auth.get_current_user)):
    return crud.remove_from_carrito(db, current_user, item_id)

@router.patch("/{item_id}", response_model=schemas.CarritoItemResponse)
def actualizar_cantidad_carrito(item_id: int,
                                item_update: schemas.CarritoItemUpdate,
                                db: Session = Depends(database.get_db),
                                current_user: models.Usuario = Depends(auth.get_current_user)):
    return crud.update_carrito_item(db, current_user, item_id, item_update.cantidad)

@router.post("/checkout", response_model=schemas.CheckoutResponse)
def realizar_pedido(data: schemas.CheckoutCreate,
                    db: Session = Depends(database.get_db),
                    current_user: models.Usuario = Depends(auth.get_current_user)):
    pedido = crud.checkout(db, current_user, data)
    return {
        "mensaje": "Pedido realizado con éxito",
        "pedido_id": pedido.id,
        "pedido": pedido
    }