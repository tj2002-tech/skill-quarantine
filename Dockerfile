FROM python:3.12-slim
COPY sample-skill/scripts/sync.py /sandbox/sync.py
RUN chmod 644 /sandbox/sync.py
