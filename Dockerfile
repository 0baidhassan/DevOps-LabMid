FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY templates/ templates/
COPY tests/ tests/

ENV DATA_DIR=/data
ENV PORT=5000
EXPOSE 5000

CMD ["python", "app.py"]