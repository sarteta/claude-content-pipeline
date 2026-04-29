FROM python:3.13-slim-bookworm AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /build

COPY pyproject.toml README.md LICENSE ./
COPY src ./src

RUN pip install --prefix=/install --no-deps . \
 && pip install --prefix=/install \
        "anthropic>=0.40.0" \
        "pydantic>=2.5.0" \
        "tenacity>=8.2.0" \
        "click>=8.1.0"


FROM python:3.13-slim-bookworm

LABEL org.opencontainers.image.source="https://github.com/sarteta/claude-content-pipeline"
LABEL org.opencontainers.image.description="Transcript-to-content pipeline using the Anthropic Claude API"
LABEL org.opencontainers.image.licenses="MIT"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN groupadd --system --gid 10001 app \
 && useradd  --system --uid 10001 --gid app --create-home app

COPY --from=builder /install /usr/local
COPY --chown=app:app prompts /home/app/prompts

USER app
WORKDIR /home/app

# ANTHROPIC_API_KEY must be provided at runtime:
#   docker run --rm -e ANTHROPIC_API_KEY=... \
#     -v "$PWD":/home/app/work ghcr.io/sarteta/claude-content-pipeline \
#     run --transcript work/input.txt --out work/out
ENTRYPOINT ["content-pipeline"]
