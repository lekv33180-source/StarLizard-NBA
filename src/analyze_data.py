import pandas as pd
import os

def analyze_data():
    print("🧠 Analyse et nettoyage du dataset fusionné...")

    data_path = "../data/processed/merged_nba_data.csv"
    cleaned_path = "../data/processed/nba_cleaned.csv"

    try:
        df = pd.read_csv(data_path)
        print(f"📊 Dataset chargé ({len(df)} lignes, {len(df.columns)} colonnes)")

        # Suppression des doublons
        df = df.drop_duplicates()
        print("🧹 Doublons supprimés")

        # Suppression des colonnes inutiles ou vides
        empty_cols = [col for col in df.columns if df[col].isnull().sum() > len(df) * 0.5]
        df = df.drop(columns=empty_cols)
        print(f"🗑️ Colonnes supprimées (trop de valeurs manquantes) : {empty_cols}")

        # Nettoyage des types de données
        for col in df.columns:
            if df[col].dtype == "object":
                df[col] = df[col].astype(str).str.strip()

        # Calcul des probabilités implicites à partir des cotes
        if "odds" in df.columns:
            df["prob_implicite"] = 1 / df["odds"]
            print("📈 Probabilités implicites ajoutées à partir des cotes")

        # Sauvegarde du fichier nettoyé
        os.makedirs("../data/processed", exist_ok=True)
        df.to_csv(cleaned_path, index=False)
        print(f"✅ Données nettoyées enregistrées dans : {cleaned_path}")
        print(f"📏 Lignes finales : {len(df)}")

    except Exception as e:
        print("❌ Erreur pendant l'analyse :", e)


if __name__ == "__main__":
    analyze_data()
