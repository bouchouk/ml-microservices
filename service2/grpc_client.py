import grpc
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'proto'))
import prediction_pb2
import prediction_pb2_grpc

# Adresse de Service 1 dans Kubernetes
SERVICE1_GRPC_HOST = os.getenv("SERVICE1_GRPC_HOST", "service1:50051")

def call_service1(features: list):
    """
    Appelle Service 1 en gRPC avec les 4 premières features.
    Retourne (label, confidence) ou (None, None) si erreur.
    """
    try:
        # On prend les 4 premières features pour matcher le format Iris
        f = features[:4] + [0.0] * max(0, 4 - len(features))
        
        channel = grpc.insecure_channel(SERVICE1_GRPC_HOST)
        stub = prediction_pb2_grpc.PredictionServiceStub(channel)
        
        response = stub.Predict(
            prediction_pb2.PredictRequest(
                feature1=float(f[0]),
                feature2=float(f[1]),
                feature3=float(f[2]),
                feature4=float(f[3])
            ),
            timeout=5  # 5 secondes max
        )
        return response.label, response.confidence
    except grpc.RpcError as e:
        print(f"gRPC error: {e.code()} - {e.details()}")
        return None, None