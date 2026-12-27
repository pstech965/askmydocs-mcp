FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

# Bake the embedding model into the image so cold starts are fast
RUN python -c "from app.embeddings import _model; _model()"
ENV HOST=0.0.0.0 PORT=8000 READ_ONLY=1
EXPOSE 8000
CMD ["python", "serve_http.py"]
