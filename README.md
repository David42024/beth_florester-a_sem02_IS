# 🌸 Bhet Florestería Premium - Centro de Control Ejecutivo

Este proyecto es una plataforma integral para la gestión de una floristería premium, que incluye un backend robusto con FastAPI, un dashboard ejecutivo con Streamlit y una base de datos PostgreSQL.

## 🚀 Formas de Ejecución

### Opción 1: Docker (Recomendado para cualquier dispositivo)

Esta opción es la más sencilla y rápida, ya que configura automáticamente la base de datos, el backend y el frontend.

**Requisitos:** Docker y Docker Compose instalados.

1.  **Clonar el repositorio:**
    ```bash
    git clone <url-del-repositorio>
    cd Deepseek_02_IngSoftware
    ```

2.  **Levantar los servicios:**
    ```bash
    docker-compose up --build
    ```

3.  **Acceder a la aplicación:**
    - **Tienda Virtual (Angular):** [http://localhost:4200](http://localhost:4200)
    - **Dashboard Admin (Streamlit):** [http://localhost:8501](http://localhost:8501)
    - **API Documentation (FastAPI):** [http://localhost:8000/docs](http://localhost:8000/docs)

4.  **Poblar la base de datos (Opcional):**
    Si deseas cargar datos de prueba iniciales:
    ```bash
    docker exec -it bhet-backend python /app/database/seed_data.py
    ```

---

### Opción 2: Instalación Manual (Sin Docker)

**Requisitos:** Python 3.10+, PostgreSQL instalado y en ejecución.

1.  **Configurar el Backend:**
    ```bash
    cd backend
    python -m venv venv
    source venv/bin/activate  # En Windows: venv\Scripts\activate
    pip install -r requirements.txt
    ```
    - Crea un archivo `.env` en la carpeta `backend` con tus credenciales de base de datos (ver `.env.example`).
    - Inicia el servidor:
      ```bash
      uvicorn app.main:app --reload
      ```

2.  **Configurar el Frontend:**
    ```bash
    cd ../frontend-streamlit
    python -m venv venv
    source venv/bin/activate  # En Windows: venv\Scripts\activate
    pip install -r requirements.txt
    ```
    - Inicia el dashboard:
      ```bash
      streamlit run app.py
      ```

---


### Opción 3: Configuración de la Tienda (Frontend Angular)

**Requisitos:** Node.js v18+ y Angular CLI instalado.

1.  **Instalar dependencias:**
    ```bash
    cd frontend-angular
    npm install
    ```

2.  **Iniciar servidor de desarrollo:**
    ```bash
    ng serve
    ```
    - Accede a la tienda en [http://localhost:4200](http://localhost:4200).

---

- **Dashboard Ejecutivo:** KPIs en tiempo real (Ventas del día, Ticket promedio, Stock crítico).
- **Reportes Profesionales:** Generación de PDFs para gestión estratégica y operacional.
- **Gestión de Inventario:** Alertas de stock mínimo y reportes de reabastecimiento automáticos.
- **Análisis de Rentabilidad:** Visualización de márgenes por producto (Venta vs Compra).
- **Seguridad:** Autenticación JWT y roles de usuario.

## 📂 Estructura del Proyecto

- `/backend`: API construida con FastAPI y SQLAlchemy.
- `/frontend-streamlit`: Dashboard interactivo para administración.
- `/database`: Scripts de migración y seeder de datos.
- `docker-compose.yml`: Orquestación de contenedores.

---
*Desarrollado para Bhet Florestería - 2026*
"# beth_florester-a_sem02_IS" 
