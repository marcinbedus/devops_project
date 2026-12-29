FROM python:3.12-slim AS builder

WORKDIR /app
RUN python -m venv /venv
ENV PATH=/venv/bin:$PATH

COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/src ./src
COPY app/migrations ./migrations
COPY app/monitor ./monitor


FROM builder AS test

COPY app/requirements-dev.txt app/pytest.ini ./
RUN pip install --no-cache-dir -r requirements-dev.txt

COPY app/tests ./tests
RUN pytest && touch /tmp/tests-passed


FROM python:3.12-slim AS final

WORKDIR /app
ENV PATH=/venv/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN useradd --system --uid 10001 --no-create-home appuser \
    && mkdir /app/output \
    && chown appuser /app/output

COPY --from=test /tmp/tests-passed /tmp/tests-passed
COPY --from=builder /venv /venv
COPY --from=builder /app/src ./src
COPY --from=builder /app/migrations ./migrations
COPY --from=builder /app/monitor ./monitor

USER appuser

EXPOSE 5000

HEALTHCHECK --interval=10s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=4)"]

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "--no-control-socket", "src:create_app()"]
