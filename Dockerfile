FROM python:3.12-slim

LABEL authors="sarkerrabi"

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
CMD ["gunicorn", "-b", ":8080", "main:app"]