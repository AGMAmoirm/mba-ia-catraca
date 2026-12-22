FROM python:3.12.16-slim
WORKDIR /app
COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-dev.txt
COPY . .
ENV PYTHONDONTWRITEBYTECODE=1
CMD ["gunicorn","-b","0.0.0.0:8000","--threads","8","-w","2","app:app"]
