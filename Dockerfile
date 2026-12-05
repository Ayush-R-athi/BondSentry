FROM python:3.12-slim

ENV UV_PROJECT_ENVIRONMENT=/opt/venv
ENV PATH=/opt/venv/bin:$PATH

WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY src ./src
COPY scripts ./scripts
COPY data/sample ./data/sample
RUN pip install --no-cache-dir uv==0.11.21 && uv sync --frozen --no-dev && useradd --create-home --uid 10001 bondsentry && chown -R bondsentry:bondsentry /app
USER bondsentry

CMD ["python", "scripts/run_public_demo.py"]
