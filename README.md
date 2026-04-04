# 🚀 ML Microservices – Kubernetes Project

## Auteurs
- Lefki Meidi
- Houssam Bouchouk

## Description
Ce projet déploie une architecture **microservices de Machine Learning** avec **Kubernetes (Minikube)**.

Le système contient :

- **Service 1 – Iris**
  - API REST Flask
  - Modèle RandomForest
  - Entrée : **4 features**
  - Base de données : **MySQL**

- **Service 2 – Wine**
  - API REST Flask
  - Modèle RandomForest
  - Entrée : **13 features**
  - Base de données : **PostgreSQL**
  - Communication interne avec **Service 1 via gRPC**

- **Ingress NGINX**
  - Point d’entrée unique
  - Routage :
    - `/service1`
    - `/service2`

## Images Docker
Les images utilisées dans Kubernetes sont publiées sur Docker Hub :

- `houssambouchouk/service1-iris`
- `houssambouchouk/service2-wine`

## Prérequis
Installer :

- Docker
- Minikube
- kubectl

## Arborescence utile
- `service1/` : microservice Iris
- `service2/` : microservice Wine
- `k8s/` : manifests Kubernetes
- `start.sh` : script de démarrage

---

# Lancement du projet

## 1) Démarrer le cluster et déployer l’application
```bash
chmod +x start.sh
./start.sh
```

Le script :
- supprime l’ancien cluster Minikube si nécessaire
- démarre Minikube
- active l’addon Ingress
- attend que le contrôleur Ingress soit prêt
- déploie MySQL, PostgreSQL, service1, service2 et l’Ingress
- attend que les déploiements soient opérationnels
- affiche l’IP à utiliser pour l’Ingress
- effectue des tests de vérification

---

## 2) Récupérer l’IP de l’Ingress
Après exécution du script, récupérer l’IP avec :

```bash
kubectl get ingress
```

Exemple de sortie :

```bash
NAME         CLASS   HOSTS      ADDRESS        PORTS   AGE
ml-ingress   nginx   ml.local   192.168.49.2   80      2m
```

Ici, l’IP de l’Ingress est :

```bash
192.168.49.2
```

---

## 3) Ajouter l’IP dans `/etc/hosts` (**obligatoire**)
Ajouter l’IP de l’Ingress associée à `ml.local` :

```bash
echo "192.168.49.2 ml.local" | sudo tee -a /etc/hosts
```

Remplacer `192.168.49.2` par l’IP réellement affichée par `kubectl get ingress`.

### Si `ml.local` existe déjà dans `/etc/hosts`
Supprimer l’ancienne ligne puis remettre la bonne IP :

```bash
sudo sed -i '/ml\.local/d' /etc/hosts
echo "192.168.49.2 ml.local" | sudo tee -a /etc/hosts
```

> Sans cette étape, les URLs `http://ml.local/...` ne fonctionneront pas.

---

# Vérification du déploiement

## Vérifier les pods
```bash
kubectl get pods
```

Les pods attendus doivent être en état `Running` :

- mysql
- postgres
- service1
- service2

## Vérifier l’Ingress
```bash
kubectl get ingress
```

## Vérifier les services
```bash
kubectl get svc
```

---

# Tests API

## 1) Health check Service 1
```bash
curl http://ml.local/service1/health
```

Réponse attendue :
```json
{"service":"service1-iris","status":"ok"}
```

## 2) Prédiction Service 1 (Iris)
Service1 attend **4 features**.

```bash
curl -X POST http://ml.local/service1/predict \
-H "Content-Type: application/json" \
-d '{"features":[5.1,3.5,1.4,0.2]}'
```

Exemple de réponse :
```json
{"confidence":1.0,"features":[5.1,3.5,1.4,0.2],"model":"Iris - RandomForest","prediction":"setosa","service":"service1"}
```

---

## 3) Health check Service 2
```bash
curl http://ml.local/service2/health
```

Réponse attendue :
```json
{"service":"service2-wine","status":"ok"}
```

## 4) Prédiction Service 2 (Wine)
Service2 attend **13 features**.

```bash
curl -X POST http://ml.local/service2/predict \
-H "Content-Type: application/json" \
-d '{"features":[14.23,1.71,2.43,15.6,127,2.8,3.06,0.28,2.29,5.64,1.04,3.92,1065]}'
```

Exemple de réponse :
```json
{"confidence":1.0,"enriched_by_service1_grpc":{"iris_confidence":null,"iris_prediction":null},"features_count":13,"model":"Wine - RandomForest","prediction":"class_0","service":"service2"}
```

---

# Points importants

## Nombre de features
- **service1** : 4 features
- **service2** : 13 features

Si le nombre de features ne correspond pas, une erreur `500 Internal Server Error` peut apparaître.

## Communication inter-services
- Communication externe : **REST**
- Communication interne : **gRPC** (`service2 -> service1`)

## Base de données
- `service1` utilise **MySQL**
- `service2` utilise **PostgreSQL**

---

# Architecture
Schéma simplifié :

```text
Browser / curl
      |
      v
   Ingress (ml.local)
      |
  +---+-------------------+
  |                       |
  v                       v
service1               service2
(Iris)                 (Wine)
  |                       |
  v                       v
MySQL                 PostgreSQL
            ^
            |
           gRPC
            |
         service1
```

---

# Commandes utiles

## Voir l’état du cluster
```bash
kubectl get pods
kubectl get svc
kubectl get ingress
```

## Voir les logs
```bash
kubectl logs deployment/service1
kubectl logs deployment/service2
```

## Décrire un pod
```bash
kubectl describe pod <nom-du-pod>
```

---

# Redémarrage propre
Si nécessaire :

```bash
minikube delete
./start.sh
```

Puis remettre la ligne correcte dans `/etc/hosts` avec l’IP de l’Ingress.

---

# Résultat attendu
À la fin :
- `http://ml.local/service1/health` fonctionne
- `http://ml.local/service1/predict` fonctionne
- `http://ml.local/service2/health` fonctionne
- `http://ml.local/service2/predict` fonctionne
- l’architecture REST + gRPC est opérationnelle sur Kubernetes
