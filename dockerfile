FROM python:3.11-slim

WORKDIR /app

COPY log_analyzer.py .

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

ENTRYPOINT ["python", "log_analyzer.py"]
CMD ["--help"]