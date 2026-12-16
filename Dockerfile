FROM python:3.15-slim@sha256:b70a7fb3e60ceaf202ec9643be7d05cfddd334840ec58c54cda64242d743e41d

RUN apt-get update \
    && apt-get install --only-upgrade -y --no-install-recommends libzstd1 \
    && python -m pip uninstall -y pip \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY --chown=10001:10001 service-info.py services.json ./

USER 10001:10001

CMD ["python", "service-info.py"]
