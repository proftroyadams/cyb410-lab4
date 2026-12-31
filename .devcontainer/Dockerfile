FROM mcr.microsoft.com/devcontainers/base:ubuntu-22.04

# Installed while the image is built, so nothing else can disturb the download.
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 \
    && rm -rf /var/lib/apt/lists/*
