FROM python:3.11-slim

WORKDIR /app

COPY src/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/static/ static/
COPY src/server.py .

ARG FLAG=flag{placeholder}
RUN echo "$FLAG" > flag.txt

EXPOSE 5000
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "5000"]
