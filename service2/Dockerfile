FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY proto/ proto/

# Génère le code Python depuis le .proto
RUN python -m grpc_tools.protoc \
    -I proto \
    --python_out=proto \
    --grpc_python_out=proto \
    proto/prediction.proto

COPY . .

EXPOSE 5001

CMD ["python", "app.py"]