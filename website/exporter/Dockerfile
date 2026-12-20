# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
# Hardened non-root offline PDF (WeasyPrint) & ePUB 3 (Pandoc) exporter (Rule Zero).

FROM sinfallas/base-python-uv:3.15@sha256:b7b2fe03853e3e26229d3f61bb0a92ccfae3251b450eb402cd5f9c57e0e530f7

USER root
WORKDIR /app

RUN DEBIAN_FRONTEND=noninteractive apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        pandoc \
        weasyprint \
        fonts-dejavu-core \
        fonts-liberation2 \
        fonts-jetbrains-mono \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

USER appuser

ENV HOME=/tmp \
    XDG_CACHE_HOME=/tmp/.cache \
    XDG_CONFIG_HOME=/tmp/.config \
    FONTCONFIG_CACHE=/tmp/fontconfig \
    PYTHONPATH=/app \
    PYTHONDONTWRITEBYTECODE=1 \
    NO_COLOR=1

HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD ["pandoc", "--version"]

ENTRYPOINT ["python3", "/app/scripts/export-docs.py"]
CMD ["--help"]
