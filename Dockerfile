FROM python:3.12.0
LABEL authors="sarkerrabi"

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
CMD ["gunicorn", "-b", ":8080", "app:app"]