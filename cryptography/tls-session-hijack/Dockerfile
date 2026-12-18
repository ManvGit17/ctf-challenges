# TLS Session Hijack - network / crypto challenge
# One image, one process, one exposed port.

FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY src/server.py .

# Static flag, same for every player.
RUN printf '%s' 'flag{tls_s3ss10n_r3sumpt10n_h1j4ck_teardr0p}' > /flag.txt && chmod 644 /flag.txt

EXPOSE 8080
CMD ["python", "server.py"]
