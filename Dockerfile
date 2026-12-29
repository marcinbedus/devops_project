FROM python:3.12-slim AS builder

WORKDIR /app
RUN python -m venv /venv
ENV PATH=/venv/bin:$PATH

COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/src ./src


FROM builder AS test

COPY app/requirements-dev.txt app/pytest.ini ./
RUN pip install --no-cache-dir -r requirements-dev.txt

COPY app/tests ./tests
RUN pytest && touch /tmp/tests-passed


FROM python:3.12-slim AS final

WORKDIR /app
ENV PATH=/venv/bin:$PATH

COPY --from=test /tmp/tests-passed /tmp/tests-passed
COPY --from=builder /venv /venv
COPY --from=builder /app/src ./src

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "src:create_app()"]
