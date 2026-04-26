from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import crud, database, auth, schemas, models

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/kpis", response_model=schemas.KPIResponse)
def obtener_kpis(db: Session = Depends(database.get_db),
                 current_user: models.Usuario = Depends(auth.get_admin_user)):
    return crud.get_kpis(db)