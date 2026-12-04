FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends bash curl git ripgrep ca-certificates \
    && rm -rf /var/lib/apt/lists/*
# TEMPORARY WORKAROUND: runtime/ holds the plugin files listed in runtime.txt, copied
# by `mise run skills:eval:prepare` (.evaluation/prepare.py). /opt/solid-coder stands in
# for ${CLAUDE_PLUGIN_ROOT}. Remove with runtime.txt once bundle evaluation or an image
# install replaces it.
COPY runtime/ /opt/solid-coder/
RUN python3.12 -m pip install --no-cache-dir -r /opt/solid-coder/requirements-runtime.txt
WORKDIR /workspace
RUN git init -q
