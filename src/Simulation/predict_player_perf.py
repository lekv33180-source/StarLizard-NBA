# src/Simulation/predict_player_perf.py
import os, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.ensemble import RandomForestRegressor
try:
    from xgboost import XGBRegressor
    HAS_XGB=True
except Exception:
    HAS_XGB=False

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
PRO = os.path.join(ROOT, 'data', 'processed')
RAW = os.path.join(ROOT, 'data', 'raw')
os.makedirs(PRO, exist_ok=True)

TARGETS=["PTS","REB","AST"]

def _to_min(x):
    if isinstance(x,str) and ":" in x:
        m,s=x.split(":"); return float(m)+float(s)/60
    return pd.to_numeric(x, errors="coerce")

def _load_hist():
    logs=pd.read_csv(os.path.join(RAW,"player_game_logs.csv"))
    logs["MIN"]=logs["MIN"].apply(_to_min)
    return logs

def _build_training(logs: pd.DataFrame):
    logs=logs.sort_values(["PLAYER_ID","GAME_DATE"])
    for n in [5,10,20]:
        for c in ["PTS","REB","AST","MIN","FGM","FGA","FG3M","FG3A","FTM","FTA","TOV","OREB","DREB","PLUS_MINUS"]:
            logs[f"{c}_r{n}"]=logs.groupby("PLAYER_ID")[c].rolling(n).mean().reset_index(0,drop=True)
    for t in TARGETS:
        logs[f"Y_{t}"]=logs.groupby("PLAYER_ID")[t].shift(-1)
    feats=[c for c in logs.columns if c.endswith(("_r5","_r10","_r20"))] + ["MIN"]
    df=logs.dropna(subset=[f"Y_{t}" for t in TARGETS])[["PLAYER_ID","PLAYER_NAME"]+feats+[f"Y_{t}" for t in TARGETS]]
    return df,feats

def _fit(X,y):
    if HAS_XGB:
        m=XGBRegressor(n_estimators=400,max_depth=5,learning_rate=0.05,
                       subsample=0.8,colsample_bytree=0.8,random_state=42,n_jobs=4)
    else:
        m=RandomForestRegressor(n_estimators=400,max_depth=12,random_state=42,n_jobs=4)
    m.fit(X,y); return m

def train_models():
    logs=_load_hist()
    df,feats=_build_training(logs)
    X=df[feats].fillna(0)
    models={}
    for t in TARGETS:
        y=df[f"Y_{t}"]
        Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=0.2,random_state=42)
        m=_fit(Xtr,ytr)
        pred=m.predict(Xte)
        print(f"[{t}] R2={r2_score(yte,pred):.3f} MAE={mean_absolute_error(yte,pred):.3f}")
        models[t]=(m,feats)
    return models

def predict_today(models):
    players=pd.read_csv(os.path.join(PRO,"players_today_features.csv"))
    _,fe=list(models.values())[0]
    X=players.filter(fe,axis=1).fillna(0)
    out=players[["PLAYER_ID","PLAYER_NAME","TEAM_ABBREVIATION","game_id"]].copy()
    for t,(m,feats) in models.items():
        out[f"proj_{t.lower()}"]=m.predict(X[feats])
    out.to_csv(os.path.join(PRO,"projected_player_stats.csv"),index=False,encoding="utf-8")
    print("[OK] projected_player_stats.csv")
    return out

if __name__=="__main__":
    predict_today(train_models())
