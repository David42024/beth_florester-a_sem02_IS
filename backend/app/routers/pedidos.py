from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import crud, database, auth, schemas, models
from typing import List

router = APIRouter(prefix="/pedidos", tags=["pedidos"])

@router.get("/", response_model=List[schemas.PedidoResponse])
def listar_pedidos(db: Session = Depends(database.get_db),
                   current_user: models.Usuario = Depends(auth.get_current_user)):
    return crud.get_pedidos(db, current_user)