FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FOUNDRY_OUTPUT_DIR=/data/model-jobs \
    FOUNDRY_FILM_DIR=/data/film-projects \
    FOUNDRY_STUDIO_HTML=/app/index.html \
    FOUNDRY_FILM_STUDIO_HTML=/app/film-studio.html \
    HOME=/home/foundry

WORKDIR /app
COPY scripts/install-foundry.sh /app/scripts/install-foundry.sh
RUN chmod +x /app/scripts/install-foundry.sh \
    && /app/scripts/install-foundry.sh

COPY trellis-backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY trellis-backend/ /app/
COPY index.html /app/index.html
COPY film-studio.html /app/film-studio.html

RUN useradd --create-home --uid 10001 foundry \
    && mkdir -p /data/model-jobs /data/film-projects \
    && chown -R foundry:foundry /data /home/foundry
USER foundry
EXPOSE 7860
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:7860/health', timeout=4)" || exit 1

CMD ["uvicorn", "engine_app:app", "--host", "0.0.0.0", "--port", "7860"]
