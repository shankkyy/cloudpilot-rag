FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY data/documents ./data/documents
ENV CHROMA_PERSIST_DIRECTORY=/app/storage/chroma
ENV DOCUMENTS_DIRECTORY=/app/data/documents
EXPOSE 8000
CMD ["sh", "-c", "python -m uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
