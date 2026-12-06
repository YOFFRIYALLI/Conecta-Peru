from pathlib import Path
import json, joblib, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.tree import DecisionTreeClassifier
from sklearn.cluster import KMeans
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix, mean_absolute_error, mean_squared_error, r2_score, silhouette_score
from sklearn.model_selection import train_test_split

ROOT=Path(__file__).resolve().parent
DATA=ROOT/"data"/"clientes_conecta_peru.csv"
OUT=ROOT/"models"; OUT.mkdir(exist_ok=True)
FEATURES=["edad","antiguedad_meses","tipo_plan","tecnologia","canal_preferido","metodo_pago","distrito","consumo_gb_mes","factura_mensual_soles","reclamos_6m","dias_sin_uso","pagos_atrasados_6m","interrupciones_6m","satisfaccion_1a5","tiene_descuento"]
NUM=["edad","antiguedad_meses","consumo_gb_mes","factura_mensual_soles","reclamos_6m","dias_sin_uso","pagos_atrasados_6m","interrupciones_6m","satisfaccion_1a5"]
CAT=[c for c in FEATURES if c not in NUM]
def prep():
    a=Pipeline([("imputer",SimpleImputer(strategy="median")),("scale",StandardScaler())])
    b=Pipeline([("imputer",SimpleImputer(strategy="most_frequent")),("onehot",OneHotEncoder(handle_unknown="ignore"))])
    return ColumnTransformer([("num",a,NUM),("cat",b,CAT)])
def cls_metrics(m,Xtr,Xte,ytr,yte):
    p_tr=m.predict(Xtr); p_te=m.predict(Xte); s=m.predict_proba(Xte)[:,1]
    return {"entrenamiento":{"accuracy":round(float(accuracy_score(ytr,p_tr)),4),"error":round(float(1-accuracy_score(ytr,p_tr)),4)},
            "prueba":{"accuracy":round(float(accuracy_score(yte,p_te)),4),"error":round(float(1-accuracy_score(yte,p_te)),4),"precision":round(float(precision_score(yte,p_te,zero_division=0)),4),"recall":round(float(recall_score(yte,p_te,zero_division=0)),4),"f1":round(float(f1_score(yte,p_te,zero_division=0)),4),"roc_auc":round(float(roc_auc_score(yte,s)),4),"matriz_confusion":confusion_matrix(yte,p_te).tolist()}}
def main():
    d=pd.read_csv(DATA); X=d[FEATURES]; y=d.abandono.astype(int)
    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
    rf=Pipeline([("prep",prep()),("model",RandomForestClassifier(n_estimators=300,max_depth=12,min_samples_leaf=3,class_weight="balanced",random_state=42,n_jobs=-1))])
    rf.fit(Xtr,ytr); m_rf=cls_metrics(rf,Xtr,Xte,ytr,yte); joblib.dump(rf,OUT/"clasificador_random_forest.joblib")
    tree=Pipeline([("prep",prep()),("model",DecisionTreeClassifier(max_depth=8,min_samples_leaf=8,class_weight="balanced",random_state=42))])
    tree.fit(Xtr,ytr); m_tree=cls_metrics(tree,Xtr,Xte,ytr,yte); joblib.dump(tree,OUT/"arbol_decision.joblib")
    yr=d.factura_proximo_mes_soles.astype(float); A,B,ya,yb=train_test_split(X,yr,test_size=.2,random_state=42)
    reg=Pipeline([("prep",prep()),("model",RandomForestRegressor(n_estimators=250,max_depth=14,min_samples_leaf=3,random_state=42,n_jobs=-1))])
    reg.fit(A,ya); pa,pb=reg.predict(A),reg.predict(B)
    m_reg={"entrenamiento":{"mae":round(float(mean_absolute_error(ya,pa)),3),"rmse":round(float(mean_squared_error(ya,pa)**.5),3),"r2":round(float(r2_score(ya,pa)),4)},"prueba":{"mae":round(float(mean_absolute_error(yb,pb)),3),"rmse":round(float(mean_squared_error(yb,pb)**.5),3),"r2":round(float(r2_score(yb,pb)),4)}}
    joblib.dump(reg,OUT/"regresor_facturacion.joblib")
    # K-Means no utiliza una variable objetivo; se evalúa con separación train/test
    # y Silhouette en el conjunto de prueba, no con accuracy ni error de clasificación.
    Xk_train, Xk_test = train_test_split(X, test_size=.2, random_state=42)
    cp=prep(); Z_train=cp.fit_transform(Xk_train); Z_test=cp.transform(Xk_test)
    km=KMeans(n_clusters=4,random_state=42,n_init=10); labels_train=km.fit_predict(Z_train); labels_test=km.predict(Z_test)
    sn=min(2500,len(Z_test)); sil=silhouette_score(Z_test,labels_test,sample_size=sn,random_state=42)
    joblib.dump({"preprocessor":cp,"model":km},OUT/"segmentacion_kmeans.joblib")
    counts=pd.Series(labels_test).value_counts().sort_index().to_dict()
    m_cluster={"entrenamiento":{"registros_agrupados":len(Xk_train)},"prueba":{"silhouette":round(float(sil),4),"numero_clusters":4,"muestras_evaluadas_silhouette":sn,"registros_evaluados":len(Xk_test),"registros_por_cluster":{str(k):int(v) for k,v in counts.items()}}}
    meta={"empresa":"Conecta Perú","caso":"Analítica predictiva para clientes de telecomunicaciones","fecha_entrenamiento":pd.Timestamp.now(tz="America/Lima").isoformat(timespec="seconds"),"dataset":{"archivo":"clientes_conecta_peru.csv","registros":len(d),"columnas":len(d.columns),"porcentaje_abandono":round(float(y.mean()*100),2),"origen":"Datos sintéticos generados con fines académicos; no representan clientes reales."},"division_datos":{"entrenamiento":.8,"prueba":.2,"random_state":42,"descripcion":"Separación 80/20. En clasificación y regresión se evalúa sobre datos no usados para ajustar el modelo."},"modelos":{"clasificacion_random_forest":{"nombre":"Clasificador Random Forest","tipo":"Clasificación","objetivo":"Predecir abandono (0/1)","caracteristicas":"Ensamble de árboles de decisión; combina múltiples árboles para clasificar y estimar la probabilidad de abandono.","configuracion":"300 árboles, profundidad máxima 12, mínimo 3 registros por hoja y balanceo de clases.","metricas":m_rf},"clasificacion_arbol_decision":{"nombre":"Árbol de Decisión","tipo":"Clasificación","objetivo":"Predecir abandono (0/1)","caracteristicas":"Modelo basado en reglas y divisiones sucesivas; permite interpretar decisiones mediante condiciones.","configuracion":"Profundidad máxima 8, mínimo 8 registros por hoja y balanceo de clases.","metricas":m_tree},"regresion_facturacion":{"nombre":"Regresor Random Forest","tipo":"Regresión","objetivo":"Estimar factura del próximo mes (S/)","caracteristicas":"Combina predicciones de varios árboles para estimar un valor numérico de facturación.","configuracion":"250 árboles, profundidad máxima 14 y mínimo 3 registros por hoja.","metricas":m_reg},"clustering_kmeans":{"nombre":"K-Means","tipo":"Clustering","objetivo":"Segmentar clientes en 4 grupos","caracteristicas":"Agrupa clientes por similitud de sus variables. No utiliza una etiqueta de respuesta, por eso no se calcula accuracy ni error de clasificación.","configuracion":"4 clusters, inicialización k-means++ de scikit-learn, 10 reinicios y random_state 42.","metricas":m_cluster}},"variables_predictoras":FEATURES,"nota":"Las métricas corresponden a datos sintéticos y no garantizan resultados con clientes reales. Para K-Means se informa Silhouette en el conjunto de prueba; esta métrica evalúa cohesión y separación de grupos, no precisión predictiva."}
    (OUT/"metadata.json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(meta,ensure_ascii=False,indent=2)); print("\\nModelos y metadatos guardados en:",OUT)
if __name__=="__main__": main()
