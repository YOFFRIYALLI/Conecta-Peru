from pathlib import Path
import json, joblib, pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
ROOT=Path(__file__).resolve().parents[1]
MODELS=ROOT/"models"; FRONT=ROOT.parent/"frontend"
app=FastAPI(title="Conecta Perú | Plataforma de modelos ML",version="2.0.0",
 description="Cuatro modelos académicos para clasificación, regresión y segmentación de clientes.")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=False,allow_methods=["*"],allow_headers=["*"])
artifacts={}; metadata={}
@app.on_event("startup")
def load():
    global artifacts,metadata
    for key,filename in {"rf":"clasificador_random_forest.joblib","tree":"arbol_decision.joblib","reg":"regresor_facturacion.joblib","cluster":"segmentacion_kmeans.joblib"}.items():
        p=MODELS/filename
        if p.exists(): artifacts[key]=joblib.load(p)
    mp=MODELS/"metadata.json"
    if mp.exists(): metadata=json.loads(mp.read_text(encoding="utf-8"))
class Customer(BaseModel):
    edad:int=Field(ge=18,le=100); antiguedad_meses:int=Field(ge=0,le=600)
    tipo_plan:str; tecnologia:str; canal_preferido:str; metodo_pago:str; distrito:str
    consumo_gb_mes:float=Field(ge=0,le=2000); factura_mensual_soles:float=Field(ge=0,le=10000)
    reclamos_6m:int=Field(ge=0,le=100); dias_sin_uso:int=Field(ge=0,le=365)
    pagos_atrasados_6m:int=Field(ge=0,le=100); interrupciones_6m:int=Field(ge=0,le=100)
    satisfaccion_1a5:int=Field(ge=1,le=5); tiene_descuento:str
def row(c): return pd.DataFrame([c.model_dump()])
def require(k):
    if k not in artifacts: raise HTTPException(503,detail=f"Modelo {k} no está cargado. Ejecuta python backend/train.py.")
@app.get("/",include_in_schema=False)
def home(): return FileResponse(FRONT/"index.html")
@app.get("/health")
def health(): return {"status":"ok","modelos_cargados":list(artifacts.keys()),"empresa":"Conecta Perú"}
@app.get("/model-info")
def info():
    if not metadata: raise HTTPException(503,detail="No hay metadatos. Ejecuta el entrenamiento.")
    return metadata
@app.post("/predict/classification")
def classification(c:Customer):
    require("rf"); p=float(artifacts["rf"].predict_proba(row(c))[0,1]); level="Alto" if p>=.7 else "Medio" if p>=.4 else "Bajo"
    return {"modelo":"Random Forest","probabilidad_abandono":round(p,4),"porcentaje":round(p*100,2),"riesgo":level,"prediccion":int(p>=.5),"recomendacion":"Contactar y revisar incidencias" if level=="Alto" else "Realizar seguimiento" if level=="Medio" else "Mantener seguimiento habitual"}
@app.post("/predict/decision-tree")
def decision_tree(c:Customer):
    require("tree"); m=artifacts["tree"]; p=float(m.predict_proba(row(c))[0,1]); level="Alto" if p>=.7 else "Medio" if p>=.4 else "Bajo"
    return {"modelo":"Árbol de Decisión","probabilidad_abandono":round(p,4),"porcentaje":round(p*100,2),"riesgo":level,"prediccion":int(p>=.5)}
@app.post("/predict/regression")
def regression(c:Customer):
    require("reg"); value=float(artifacts["reg"].predict(row(c))[0])
    return {"modelo":"Random Forest Regressor","factura_estimada_soles":round(value,2),"moneda":"PEN","descripcion":"Estimación de la factura del próximo mes."}
@app.post("/predict/clustering")
def clustering(c:Customer):
    require("cluster"); bundle=artifacts["cluster"]; z=bundle["preprocessor"].transform(row(c)); label=int(bundle["model"].predict(z)[0])
    descriptions=["Uso moderado y perfil estable","Alto consumo y facturación","Clientes con señales de atención","Clientes de bajo consumo"]
    return {"modelo":"K-Means","segmento":label+1,"descripcion":descriptions[label],"total_segmentos":4}
@app.get("/sample-customer")
def sample():
    return {"edad":34,"antiguedad_meses":18,"tipo_plan":"Postpago","tecnologia":"5G","canal_preferido":"App","metodo_pago":"Yape/Plin","distrito":"Lima","consumo_gb_mes":42.5,"factura_mensual_soles":79.9,"reclamos_6m":2,"dias_sin_uso":18,"pagos_atrasados_6m":1,"interrupciones_6m":3,"satisfaccion_1a5":2,"tiene_descuento":"No"}
