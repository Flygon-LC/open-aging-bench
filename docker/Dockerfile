# The sandbox image: Python and the pinned libraries, nothing else. Submissions run in it with
# --network none, a read-only root, no capabilities, as nobody (see bench/check.py run_docker).
# The base is pinned by digest (python:3.12-slim-bookworm, multi-arch index, 2026-11-24).
FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --disable-pip-version-check -r /tmp/requirements.txt && rm /tmp/requirements.txt
WORKDIR /work
USER 65534:65534
