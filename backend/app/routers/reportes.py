from fastapi import APIRouter, Depends, Body, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import date
import io
import logging
from .. import database, auth, reports

# Configurar logger
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/reportes", tags=["reportes"])

class FechasReporte(BaseModel):
    fecha_inicio: date
    fecha_fin: date

@router.post("/operacional")
def reporte_operacional(fechas: FechasReporte,
                        db: Session = Depends(database.get_db),
                        current_user = Depends(auth.get_admin_user)):
    try:
        buf = io.BytesIO()
        reports.generar_reporte_operacional(db, buf, fechas.fecha_inicio, fechas.fecha_fin)
        buf.seek(0)
        return StreamingResponse(buf, media_type="application/pdf",
                                 headers={"Content-Disposition": "attachment; filename=reporte_operacional.pdf"})
    except Exception as e:
        logger.error(f"Error generando reporte operacional: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error al generar el reporte: {str(e)}")

class ConfigGestion(BaseModel):
    incluir_rentabilidad: bool = True
    incluir_pareto: bool = True
    incluir_comparativa: bool = False

@router.post("/gestion")
def reporte_gestion(config: ConfigGestion = Body(...),
                    db: Session = Depends(database.get_db),
                    current_user = Depends(auth.get_admin_user)):
    try:
        buf = io.BytesIO()
        reports.generar_reporte_gestion(db, buf, config.dict())
        buf.seek(0)
        return StreamingResponse(buf, media_type="application/pdf",
                                 headers={"Content-Disposition": "attachment; filename=reporte_gestion.pdf"})
    except Exception as e:
        logger.error(f"Error generando reporte de gestión: {str(e)}")
        # Log del error completo para depuración
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error en el servidor: {str(e)}")

@router.post("/abastecimiento")
def reporte_abastecimiento(db: Session = Depends(database.get_db),
                           current_user = Depends(auth.get_current_user)):
    try:
        buf = io.BytesIO()
        reports.generar_reporte_abastecimiento(db, buf)
        buf.seek(0)
        return StreamingResponse(buf, media_type="application/pdf",
                                 headers={"Content-Disposition": "attachment; filename=reporte_abastecimiento.pdf"})
    except Exception as e:
        logger.error(f"Error generando reporte de abastecimiento: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error al generar el reporte: {str(e)}")