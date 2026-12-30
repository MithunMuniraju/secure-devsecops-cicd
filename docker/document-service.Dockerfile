
FROM python:3.12-slim-bookworm

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY database/ ./database/
COPY services/document-service/app.py ./services/document-service/app.py

EXPOSE 5002

CMD ["python", "services/document-service/app.py"]
