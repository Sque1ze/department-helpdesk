FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

USER root

# Remove unused Yarn APT repository with an invalid signing key.
RUN rm -f /etc/apt/sources.list.d/yarn.list

# Install GitHub CLI for repository management.
RUN apt-get update \
    && apt-get install -y --no-install-recommends gh \
    && rm -rf /var/lib/apt/lists/*
