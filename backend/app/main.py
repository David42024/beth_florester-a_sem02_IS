from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers.usuarios import router as usuarios_router
from .routers.productos import router as productos_router
from .routers.carrito import router as carrito_router
from .routers.pedidos import router as pedidos_router
from .routers.dashboard import router as dashboard_router
from .routers.reportes import router as reportes_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Bhet Florestería API", version="2.0.0")

origins = [
    "http://localhost:4200",
    "http://localhost:8501",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(usuarios_router)
app.include_router(productos_router)
app.include_router(carrito_router)
app.include_router(pedidos_router)
app.include_router(dashboard_router)
app.include_router(reportes_router)

@app.get("/")
def root():
    return {"mensaje": "API funcionando"}