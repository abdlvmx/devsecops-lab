FROM python:3.15-slim

WORKDIR /app

COPY --chown=10001:10001 service-info.py services.json ./

USER 10001:10001

CMD ["python", "service-info.py"]
