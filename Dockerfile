FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app

RUN addgroup --system avas && adduser --system --ingroup avas avas
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

USER avas
EXPOSE 8090
HEALTHCHECK --interval=15s --timeout=3s --start-period=10s --retries=5 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8090/health/live', timeout=2)" || exit 1
CMD ["uvicorn", "avas_ai.main:app", "--host", "0.0.0.0", "--port", "8090", "--proxy-headers", "--no-server-header"]
