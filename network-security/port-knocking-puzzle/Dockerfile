# The Port-Knocking Puzzle - network challenge
FROM python:3.9-slim

WORKDIR /app

COPY src/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/server.py .

EXPOSE 8000

CMD ["python", "server.py"]
