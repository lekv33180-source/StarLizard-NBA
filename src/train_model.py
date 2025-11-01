import pandas as pd
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix
import joblib

def train_model():
    print("🤖 Entraînement du modèle de prédiction NBA...")

    data_path = "../data/processed/nba_cleaned.csv"
    model_path = "../models/nba_predictor.pkl"

    try:
        df = pd.read_csv(data_path)
        print(f"📊 Données chargées ({len(df)} lignes, {len(df.columns)} colonnes)")

        # Supposons que ton dataset contient une colonne "HOME_TEAM_WINS"
        # (1 si l'équipe à domicile gagne, 0 sinon)
        if "HOME_TEAM_WINS" not in df.columns:
            print("⚠️ Colonne 'HOME_TEAM_WINS' manquante — création fictive (test)")
            df["HOME_TEAM_WINS"] = (df.index % 2).astype(int)

        # Sélection des features pertinentes (tu pourras en ajouter plus tard)
        features = [col for col in df.columns if col not in ["HOME_TEAM_WINS", "home_team", "away_team"]]
        X = df[features]
        y = df["HOME_TEAM_WINS"]

        # Conversion en valeurs numériques
        X = pd.get_dummies(X, drop_first=True)

        # Découpage train / test
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        # Modèle : Random Forest
        model = RandomForestClassifier(n_estimators=200, random_state=42)
        model.fit(X_train, y_train)

        # Évaluation
        preds = model.predict(X_test)
        acc = accuracy_score(y_test, preds)
        cm = confusion_matrix(y_test, preds)

        print(f"✅ Modèle entraîné avec succès ! Précision : {acc*100:.2f}%")
        print("📉 Matrice de confusion :")
        print(cm)

        # Enregistrement du modèle
        os.makedirs("../models", exist_ok=True)
        joblib.dump(model, model_path)
        print(f"💾 Modèle sauvegardé dans : {model_path}")

    except Exception as e:
        print("❌ Erreur pendant l'entraînement :", e)


if __name__ == "__main__":
    train_model()
