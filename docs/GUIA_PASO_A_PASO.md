# Guía de ejecución y despliegue — Conecta Perú

## A. Preparación (VS Code)
1. Extrae el ZIP y abre la carpeta raíz `ConectaPeru_Proyecto_Pro` en VS Code.
2. Abre Terminal → Nueva terminal.
3. Ejecuta:
```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r backend\requirements.txt
```
Si ya existe `.venv` creado con Python 3.14, desactívalo (`deactivate`), elimínalo (`Remove-Item -Recurse -Force .venv`) y créalo con `py -3.12 -m venv .venv`.

## B. Entrenar los cuatro modelos
Desde la raíz:
```powershell
python backend\train.py
```
Espera a que aparezca el resumen JSON. Se crean cuatro archivos `.joblib` y `metadata.json` dentro de `backend/models/`. Guarda una captura de las métricas impresas como evidencia.

## C. Ejecutar la plataforma
```powershell
uvicorn backend.app.main:app --reload --port 8000
```
Abre `http://127.0.0.1:8000`. No cierres la terminal. Prueba los cuatro módulos con el botón de ejemplo y luego con datos propios.
API docs: `http://127.0.0.1:8000/docs`; estado: `/health`; metadatos: `/model-info`.

## D. Evidencias solicitadas
1. Terminal con registros y métricas al ejecutar `python backend\train.py`.
2. Panel principal con el menú de cuatro modelos.
3. Captura de una predicción en cada modelo.
4. Sección “Métricas ML” mostrando métricas train/test y matriz de confusión.
5. `/docs` y `/health` de FastAPI.
6. Docker ejecutándose, si se solicita.
7. Repositorio GitHub.
8. URL pública de Render y, adicionalmente, URL de Vercel si se publica frontend separado.

## E. GitHub
Crea un repositorio vacío, por ejemplo `conecta-peru-ml`. En terminal, desde la raíz:
```powershell
git init
git add .
git status
git commit -m "Conecta Peru - plataforma de cuatro modelos ML"
git branch -M main
git remote add origin https://github.com/TU-USUARIO/conecta-peru-ml.git
git push -u origin main
```
Cambia `TU-USUARIO` por tu usuario. No publiques contraseñas, API keys ni tokens. El CSV sintético sí debe subirse para que Docker pueda entrenar al construir la imagen.

## F. Render (despliegue completo más sencillo)
1. En Render, elige New → Web Service y conecta el repositorio.
2. Runtime: Docker; Branch: main; Root Directory vacío; Dockerfile `./Dockerfile`.
3. Health Check Path: `/health`.
4. Crea el servicio y espera el build. El Dockerfile entrena los cuatro modelos en la etapa de construcción y copia los artefactos al contenedor final.
5. Prueba la URL pública: menú, cuatro modelos, métricas y `/health`.

## G. Vercel (frontend separado)
El frontend se puede publicar en Vercel, pero la API y los modelos permanecen en Render:
1. Despliega primero el servicio completo en Render y copia su URL pública, por ejemplo `https://conecta-peru-api.onrender.com`.
2. En Vercel crea un proyecto desde el mismo repositorio y selecciona como **Root Directory** `frontend`. Framework preset: Other; Build Command vacío; Output Directory `.` (la interfaz de Vercel puede cambiar).
3. En la web publicada, entra a **Conexión API** en el menú y pega la URL de Render; pulsa Guardar conexión y Probar conexión. La URL queda guardada en ese navegador.
4. Si el frontend estático y la API se despliegan por separado, revisa que el backend permita el dominio de Vercel en CORS. El código incluye CORS abierto para facilitar la práctica; restringe a tu dominio final para una entrega real.

## H. Chatbot
El menú incluye un asistente local FAQ sin API key. Si el profesor exige específicamente LangChain/OpenAI, se debe implementar con credenciales propias/permitidas; nunca colocar una API key privada en el JavaScript del frontend ni subirla a GitHub.

## I. Problemas frecuentes
- `python` usa 3.14: recrea `.venv` con `py -3.12 -m venv .venv`.
- Modelo no encontrado: ejecuta `python backend\train.py` antes de Uvicorn.
- Página sin conexión: confirma que Uvicorn esté activo y que el indicador superior diga API conectada.
- Vercel muestra página pero no predice: abre Conexión API y pega la URL pública de Render.
- Puerto ocupado: usa `--port 8001` y visita el mismo puerto.
