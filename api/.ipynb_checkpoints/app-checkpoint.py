"""
API Flask - Prédiction de l'accord d'un prêt bancaire
Mini-projet Machine Learning - ISI Kef

Lancement :  python app.py   (depuis le dossier api)
Adresse   :  http://127.0.0.1:5000
"""

import os

import joblib
import pandas as pd
from flask import Flask, jsonify, request
from flask_cors import CORS

# ---------------------------------------------------------------
# 1. Chargement du modèle (une seule fois, au démarrage de l'API)
# ---------------------------------------------------------------
DOSSIER_API = os.path.dirname(os.path.abspath(__file__))
CHEMIN_MODELE = os.path.join(DOSSIER_API, "..", "model", "model.joblib")
modele = joblib.load(CHEMIN_MODELE)

app = Flask(__name__)
CORS(app)  # autorise l'application web à appeler l'API

# ---------------------------------------------------------------
# 2. Description des champs attendus
# ---------------------------------------------------------------
CHAMPS_NUMERIQUES = [
    "age", "years_employed", "annual_income", "credit_score",
    "credit_history_years", "savings_assets", "current_debt",
    "defaults_on_file", "delinquencies_last_2yrs", "derogatory_marks",
    "loan_amount", "interest_rate",
]

VALEURS_CATEGORIELLES = {
    "occupation_status": ["Employed", "Self-Employed", "Student"],
    "product_type": ["Credit Card", "Personal Loan", "Line of Credit"],
    "loan_intent": ["Personal", "Education", "Medical", "Business",
                    "Home Improvement", "Debt Consolidation"],
}

# Ordre exact des colonnes utilisé pendant l'entraînement
ORDRE_COLONNES = [
    "age", "occupation_status", "years_employed", "annual_income",
    "credit_score", "credit_history_years", "savings_assets", "current_debt",
    "defaults_on_file", "delinquencies_last_2yrs", "derogatory_marks",
    "product_type", "loan_intent", "loan_amount", "interest_rate",
    "debt_to_income_ratio", "loan_to_income_ratio",
]


def valider(donnees):
    """Vérifie les données reçues. Retourne (donnees_propres, erreurs)."""
    erreurs = []
    propres = {}

    for champ in CHAMPS_NUMERIQUES:
        if champ not in donnees:
            erreurs.append(f"Champ manquant : {champ}")
            continue
        try:
            propres[champ] = float(donnees[champ])
        except (TypeError, ValueError):
            erreurs.append(f"Le champ {champ} doit être un nombre")

    for champ, valeurs in VALEURS_CATEGORIELLES.items():
        if champ not in donnees:
            erreurs.append(f"Champ manquant : {champ}")
        elif donnees[champ] not in valeurs:
            erreurs.append(f"Valeur invalide pour {champ}. Valeurs acceptées : {valeurs}")
        else:
            propres[champ] = donnees[champ]

    if not erreurs and propres["annual_income"] <= 0:
        erreurs.append("annual_income doit être strictement positif")

    return propres, erreurs


# ---------------------------------------------------------------
# 3. Routes de l'API
# ---------------------------------------------------------------
@app.route("/", methods=["GET"])
def accueil():
    """Vérifie que l'API fonctionne."""
    return jsonify({"message": "API de prédiction de prêt opérationnelle",
                    "routes": ["GET /", "GET /info", "POST /predict"]})


@app.route("/info", methods=["GET"])
def info():
    """Décrit le format d'entrée attendu."""
    return jsonify({"champs_numeriques": CHAMPS_NUMERIQUES,
                    "champs_categoriels": VALEURS_CATEGORIELLES})


@app.route("/predict", methods=["POST"])
def predire():
    """Reçoit un client en JSON et renvoie la décision prédite."""
    donnees = request.get_json(silent=True)
    if donnees is None:
        return jsonify({"erreur": "Le corps de la requête doit être du JSON"}), 400

    propres, erreurs = valider(donnees)
    if erreurs:
        return jsonify({"erreurs": erreurs}), 400

    # Les ratios sont calculés automatiquement, comme dans le dataset
    propres["debt_to_income_ratio"] = round(propres["current_debt"] / propres["annual_income"], 3)
    propres["loan_to_income_ratio"] = round(propres["loan_amount"] / propres["annual_income"], 3)

    X = pd.DataFrame([propres])[ORDRE_COLONNES]
    prediction = int(modele.predict(X)[0])
    probabilite = float(modele.predict_proba(X)[0][1])

    return jsonify({
        "prediction": prediction,
        "decision": "Prêt accordé" if prediction == 1 else "Prêt refusé",
        "probabilite_accord": round(probabilite, 3),
        "ratios_calcules": {
            "debt_to_income_ratio": propres["debt_to_income_ratio"],
            "loan_to_income_ratio": propres["loan_to_income_ratio"],
        },
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)