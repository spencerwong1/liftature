# The API in a container:
#   docker build -t liftature-api .
#   docker run -p 8000:8000 --env-file .env.docker liftature-api
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    FASTEMBED_CACHE_PATH=/app/models
WORKDIR /app

# libraries first: this slow layer is reused until the requirements change
COPY requirements.txt requirements-api.txt ./
RUN pip install --no-cache-dir -r requirements-api.txt

# don't run as root
RUN useradd --create-home app && mkdir models && chown app models
USER app

COPY src ./src
# download the two search models now, so a new container doesn't on its first question
RUN cd src && python -c "import rag; rag.embedder(); rag.reranker()"

EXPOSE 8000
CMD ["uvicorn", "api:app", "--app-dir", "src", "--host", "0.0.0.0", "--port", "8000"]
