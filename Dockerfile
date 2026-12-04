# Research execution environment. No private datasets or credentials.
FROM openpolicyagent/opa:1.0.0-static AS opa
FROM python:3.12.10-slim-bookworm
COPY --from=opa /opa /usr/local/bin/opa
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONPATH=/workspace/src:/workspace GIT_OPTIONAL_LOCKS=0
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && git config --global --add safe.directory /workspace
RUN python -m pip install --no-cache-dir PyYAML==6.0.2 defusedxml==0.7.1 pytest==8.3.5 hatchling==1.27.0
WORKDIR /build
COPY pyproject.toml README.md ./
COPY src ./src
RUN python -m pip install --no-cache-dir --no-deps --no-build-isolation .
WORKDIR /workspace
ENTRYPOINT ["python", "-m", "benchmarks.docker_research"]
CMD ["full"]
