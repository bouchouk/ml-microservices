#!/bin/bash
set -euo pipefail

echo "==> Reset Minikube"
minikube delete >/dev/null 2>&1 || true

echo "==> Start Minikube"
minikube start --memory=2500mb

echo "==> Enable ingress addon"
minikube addons enable ingress

echo "==> Wait for ingress controller"
kubectl wait --namespace ingress-nginx \
  --for=condition=ready pod \
  --selector=app.kubernetes.io/component=controller \
  --timeout=180s

echo "==> Deploy Kubernetes resources"
kubectl apply -f k8s/

echo "==> Wait for databases"
kubectl rollout status deployment/mysql --timeout=180s
kubectl rollout status deployment/postgres --timeout=180s

echo "==> Wait for services"
kubectl rollout status deployment/service1 --timeout=300s
kubectl rollout status deployment/service2 --timeout=300s

echo "==> Wait for ingress resource"
INGRESS_IP=""
for i in $(seq 1 30); do
  INGRESS_IP=$(kubectl get ingress ml-ingress -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || true)
  if [ -n "${INGRESS_IP}" ]; then
    break
  fi
  sleep 2
done

if [ -z "${INGRESS_IP}" ]; then
  echo "WARNING: ingress IP not yet populated in status."
  echo "Run: kubectl get ingress"
else
  echo "Ingress IP: ${INGRESS_IP}"
fi

echo
echo "==> Current resources"
kubectl get pods
echo
kubectl get svc
echo
kubectl get ingress

echo
if [ -n "${INGRESS_IP}" ]; then
  echo "==> IMPORTANT: add this line to /etc/hosts"
  echo "${INGRESS_IP} ml.local"
  echo
  echo "Example:"
  echo "echo \"${INGRESS_IP} ml.local\" | sudo tee -a /etc/hosts"
  echo
  echo "If ml.local already exists:"
  echo "sudo sed -i '/ml\\.local/d' /etc/hosts && echo \"${INGRESS_IP} ml.local\" | sudo tee -a /etc/hosts"
  echo
  echo "==> Quick tests without editing /etc/hosts yet"
  echo "Service1 health:"
  curl -s -H "Host: ml.local" "http://${INGRESS_IP}/service1/health" || true
  echo
  echo "Service2 health:"
  curl -s -H "Host: ml.local" "http://${INGRESS_IP}/service2/health" || true
  echo
fi

echo
echo "==> After updating /etc/hosts, test with:"
echo "curl http://ml.local/service1/health"
echo "curl http://ml.local/service2/health"
echo "curl -X POST http://ml.local/service1/predict -H \"Content-Type: application/json\" -d '{\"features\":[5.1,3.5,1.4,0.2]}'"
echo "curl -X POST http://ml.local/service2/predict -H \"Content-Type: application/json\" -d '{\"features\":[14.23,1.71,2.43,15.6,127,2.8,3.06,0.28,2.29,5.64,1.04,3.92,1065]}'"

echo
echo "==> Done"
