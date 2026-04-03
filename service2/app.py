from flask import Flask, request, jsonify
from model import wine_model
from db import init_db, save_prediction, get_all_predictions
from grpc_client import call_service1

app = Flask(__name__)

from flask_cors import CORS
CORS(app)

# ── REST Endpoints ─────────────────────────────────────────────────────────
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "service2-wine"})

@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json()
    # Wine dataset a 13 features
    features = data.get("features", [
        13.2, 1.78, 2.14, 11.2, 100.0,
        2.65, 2.76, 0.26, 1.28, 4.38,
        1.05, 3.4, 1050.0
    ])

    # Prédiction Wine locale
    label, confidence = wine_model.predict(features)

    # Appel gRPC vers Service 1 (Iris) pour enrichir la réponse
    iris_label, iris_confidence = call_service1(features)

    # Sauvegarde en PostgreSQL
    save_prediction(features, label, confidence, iris_label)

    response = {
        "service": "service2",
        "model": "Wine - RandomForest",
        "features_count": len(features),
        "prediction": label,
        "confidence": round(confidence, 4),
        "enriched_by_service1_grpc": {
            "iris_prediction": iris_label,
            "iris_confidence": round(iris_confidence, 4) if iris_confidence else None
        }
    }
    return jsonify(response)

@app.route("/history", methods=["GET"])
def history():
    rows = get_all_predictions()
    for row in rows:
        if row.get("created_at"):
            row["created_at"] = str(row["created_at"])
    return jsonify(rows)

# ── Startup ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5001)