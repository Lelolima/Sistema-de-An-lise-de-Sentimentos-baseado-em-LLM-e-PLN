FROM python:3.12-slim
WORKDIR /app
COPY requirements-ci.txt .
RUN pip install --no-cache-dir -r requirements-ci.txt
COPY src/ ./src/
EXPOSE 8000
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
CMD ["python", "-m", "uvicorn", "src.sentiment_analysis.api.main:api", "--host", "0.0.0.0", "--port", "8000", "--no-proxy-headers"]
