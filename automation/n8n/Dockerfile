FROM docker.n8n.io/n8nio/n8n:latest
USER root
RUN apk add --no-cache ffmpeg python3 py3-pip py3-virtualenv
RUN python3 -m venv /opt/futuredecoded-venv \
 && /opt/futuredecoded-venv/bin/pip install --no-cache-dir requests edge-tts
COPY automation/futuredecoded/render_and_deliver.py /opt/futuredecoded/render_and_deliver.py
RUN mkdir -p /opt/futuredecoded/output && chown -R node:node /opt/futuredecoded
USER node
