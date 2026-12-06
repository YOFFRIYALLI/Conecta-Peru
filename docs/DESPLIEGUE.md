# Despliegue de Conecta Perú con un solo enlace

Esta versión publica el frontend y la API juntos en un único servicio FastAPI. No se necesita Vercel ni configurar una segunda dirección.

## 1. Preparar GitHub

1. Crea un repositorio público en GitHub, por ejemplo `conecta-peru-ml`.
2. Abre PowerShell en la carpeta raíz del proyecto.
3. Ejecuta:

```powershell
git init
git add .
git status
git commit -m "Conecta Peru - cuatro modelos de Machine Learning"
git branch -M main
git remote add origin https://github.com/TU-USUARIO/conecta-peru-ml.git
git push -u origin main
```

Reemplaza `TU-USUARIO` por tu usuario de GitHub. El `.gitignore` excluye el entorno virtual, archivos temporales y modelos binarios. El CSV sintético sí se sube; Docker entrena los modelos durante la construcción.

## 2. Crear el servicio en Render

1. En Render, selecciona **New → Web Service**.
2. Conecta el repositorio de GitHub.
3. Selecciona Runtime **Docker** y la rama `main`.
4. Deja Root Directory vacío y utiliza el `Dockerfile` de la raíz.
5. Configura Health Check Path como `/health`.
6. Crea el servicio y espera a que termine la construcción.

El Dockerfile instala las dependencias, ejecuta `python backend/train.py`, guarda los cuatro modelos y sus metadatos, y prepara FastAPI para servir también el frontend.

## 3. Comprobar el único enlace

Cuando Render entregue la URL pública:

- `/` muestra la plataforma Conecta Perú.
- `/docs` muestra la documentación de la API.
- `/health` comprueba que la API esté activa.
- `/model-info` devuelve los metadatos y métricas de entrenamiento y prueba.

El profesor puede utilizar la URL principal para navegar por la plataforma y probar los cuatro modelos. No se requiere una URL separada para el frontend.

## 4. Si se realizan cambios

Guarda los cambios, ejecuta `git add .`, `git commit -m "Actualización de Conecta Perú"` y `git push`. Render volverá a construir el servicio desde GitHub.

## Importante

Los datos son sintéticos y las métricas describen el rendimiento sobre ese conjunto de datos. Deben presentarse de forma transparente; no representan una garantía de rendimiento con clientes reales.
