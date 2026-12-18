# WebSocket Masking Mismatch - web / networking challenge
# One image, one process, one exposed port.

FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY src/server.py .

# Static flag, same for every player.
RUN printf '%s' 'flag{w3b50ck3t_m45k1n9_d35ync_f4t4l_fl4w}' > /flag.txt && chmod 644 /flag.txt

EXPOSE 8000
CMD ["python", "server.py"]
