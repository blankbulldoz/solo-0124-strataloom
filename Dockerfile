FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 LOOM_HOST=0.0.0.0
WORKDIR /srv/loom
COPY loom loom
COPY web web
COPY examples examples
COPY server.py .
USER 65534:65534
EXPOSE 8764
CMD ["python3", "server.py"]
