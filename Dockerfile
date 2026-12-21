FROM python:3.15-slim@sha256:08a4c22c92b79ec821a7ad49768480039ee5b7accac3955228e75366e30abc8e

RUN apt-get update \
    && apt-get install --only-upgrade -y --no-install-recommends \
        libc-bin \
        libc6 \
        libssl3t64 \
        libzstd1 \
        login.defs \
        openssl \
        openssl-provider-legacy \
        passwd \
    && python -m pip uninstall -y pip \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY --chown=10001:10001 service-info.py services.json ./

USER 10001:10001

CMD ["python", "service-info.py"]
