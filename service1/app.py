from flask import Flask, request, jsonify
from model import iris_model
from db import init_db, save_prediction, get_all_predictions
import grpc
from concurrent import futures
import threading
import sys
import os

# Import gRPC generated code
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'proto'))
import prediction_pb2
import prediction_pb2_grpc

app = Flask(__name__)

from flask_cors import CORS
CORS(app)

# ── gRPC Server (Service 1 EST le serveur gRPC) ──────────────────────────────
class PredictionServicer(prediction_pb2_grpc.PredictionServiceServicer):
    def Predict(self, request, context):
        features = [request.feature1, request.feature2,
                    request.feature3, request.feature4]
        label, confidence = iris_model.predict(features)
        return prediction_pb2.PredictResponse(label=label, confidence=confidence)

def start_grpc_server():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=5))
    prediction_pb2_grpc.add_PredictionServiceServicer_to_server(
        PredictionServicer(), server
    )
    server.add_insecure_port("[::]:50051")
    server.start()
    print("gRPC server started on port 50051")
    server.wait_for_termination()

# ── REST Endpoints ────────────────────────────────────────────────────────────
from flask import Flask, request, jsonify, send_from_directory
import os

app = Flask(__name__)

FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))

@app.route("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "service1-iris"})

@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json()
    features = data.get("features", [5.1, 3.5, 1.4, 0.2])
    
    label, confidence = iris_model.predict(features)
    save_prediction(features, label, float(confidence))
    
    return jsonify({
        "service": "service1",
        "model": "Iris - RandomForest",
        "features": features,
        "prediction": label,
        "confidence": round(confidence, 4)
    })

@app.route("/history", methods=["GET"])
def history():
    rows = get_all_predictions()
    # Convert datetime to string for JSON serialization
    for row in rows:
        if row.get("created_at"):
            row["created_at"] = str(row["created_at"])
    return jsonify(rows)

# ── Startup ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    # Lance gRPC dans un thread séparé
    grpc_thread = threading.Thread(target=start_grpc_server, daemon=True)
    grpc_thread.start()
    # Lance Flask sur port 5000
    app.run(host="0.0.0.0", port=5000)


