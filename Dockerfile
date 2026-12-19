FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir Flask==3.1.2 gunicorn==23.0.0
COPY . .
ENV PYTHONDONTWRITEBYTECODE=1
CMD ["gunicorn","-b","0.0.0.0:8000","--threads","8","-w","2","app:app"]
