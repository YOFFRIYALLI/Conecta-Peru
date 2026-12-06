# Conecta Perú — Plataforma de cuatro modelos de Machine Learning

Proyecto académico de una empresa ficticia de telecomunicaciones. Incluye una base de datos sintética de 15,000 registros, cuatro modelos entrenados, una interfaz web, API y métricas documentadas en metadatos.

## Dataset
- CSV: `backend/data/clientes_conecta_peru.csv`
- Registros: **15,000**
- Columnas: **18**
- Objetivos: `abandono` y `factura_proximo_mes_soles`
- Los datos son sintéticos y no representan clientes reales.

## Cuatro modelos
1. **Clasificación — Random Forest:** predice abandono.
2. **Regresión — Random Forest Regressor:** estima la factura del próximo mes.
3. **Clustering — K-Means:** segmenta clientes en cuatro grupos.
4. **Clasificación — Árbol de Decisión:** predice abandono mediante reglas.

El script `backend/train.py` entrena los modelos y genera `backend/models/metadata.json`. Los metadatos incluyen características, configuración y métricas de entrenamiento/prueba. Para clasificación se calculan Accuracy, error, Precision, Recall, F1, ROC-AUC y matriz de confusión. Para regresión se calculan MAE, RMSE y R². Para K-Means se informa Silhouette y distribución de grupos; K-Means no utiliza etiquetas de respuesta, por lo que no corresponde calcular Accuracy o error de clasificación.

## Ejecutar en Windows / VS Code
Desde la carpeta raíz del proyecto:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r backend\requirements.txt
python backend\train.py
uvicorn backend.app.main:app --reload --port 8000
```

Abre:
- Plataforma: http://127.0.0.1:8000
- Documentación API: http://127.0.0.1:8000/docs
- Estado: http://127.0.0.1:8000/health
- Metadatos: http://127.0.0.1:8000/model-info

Mantén abierta la terminal donde se ejecuta Uvicorn mientras pruebas.

## Despliegue público: un solo enlace
La opción elegida es GitHub + Render. Render construye el contenedor Docker, entrena los modelos y sirve frontend y API desde el mismo servicio. La página está en `/`, sin necesidad de publicar el frontend en Vercel por separado. Sigue `docs/DESPLIEGUE.md`.

## Interpretación responsable de resultados
Las métricas se muestran tal como resultan del entrenamiento. En clasificación, el error es `1 - accuracy`. En regresión, MAE y RMSE se expresan en soles; R² mide qué proporción de variabilidad explica el modelo. En clustering, Silhouette evalúa cohesión y separación de grupos. Un valor bajo de Silhouette indica que los grupos se encuentran poco separados.

Los resultados se obtuvieron con datos sintéticos y no deben presentarse como garantía de rendimiento con datos reales.
