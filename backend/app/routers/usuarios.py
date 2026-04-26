from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import schemas, database, crud, auth

router = APIRouter(prefix="/usuarios", tags=["usuarios"])

@router.post("/register", response_model=schemas.UsuarioResponse, status_code=201)
def register(user: schemas.UsuarioCreate, db: Session = Depends(database.get_db)):
    return crud.create_user(db, user)

@router.post("/login", response_model=schemas.Token)
def login(form_data: schemas.UsuarioLogin, db: Session = Depends(database.get_db)):
    user = crud.get_user_by_email(db, form_data.email)
    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")
    access_token = auth.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}