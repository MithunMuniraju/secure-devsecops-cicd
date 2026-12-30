
FROM python:3.12-slim-bookworm

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY database/ ./database/
COPY services/user-service/app.py ./services/user-service/app.py

EXPOSE 5001

CMD ["python", "services/user-service/app.py"]
