FROM alpine:3.20
RUN apk add --no-cache git
COPY src/make_repo.sh /tmp/make_repo.sh
RUN sh /tmp/make_repo.sh /challenge && rm /tmp/make_repo.sh
