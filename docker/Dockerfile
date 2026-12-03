# Three stages, all built by `docker compose up` (see docker-compose.yml):
#   dar    - builds the Daml patterns with dpm
#   canton - Canton open-source release, runs the local network
#   bench  - Python benchmark plus the DAR from the first stage

# ---------------------------------------------------------------- dar
FROM eclipse-temurin:21-jdk AS dar
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl ca-certificates ncurses-bin \
 && rm -rf /var/lib/apt/lists/*
ARG DPM_VERSION=3.7.1
RUN curl -fsSL https://get.digitalasset.com/install/install.sh | sh -s "${DPM_VERSION}"
ENV PATH=/root/.dpm/bin:$PATH
WORKDIR /src
COPY daml/cost-patterns/daml.yaml ./
COPY daml/cost-patterns/daml/ ./daml/
RUN dpm build

# ---------------------------------------------------------------- canton
FROM eclipse-temurin:21-jre AS canton
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl ca-certificates \
 && rm -rf /var/lib/apt/lists/*
ARG CANTON_VERSION=3.7.2
RUN curl -fsSL "https://github.com/digital-asset/canton/releases/download/v${CANTON_VERSION}/canton-open-source-${CANTON_VERSION}.tar.gz" \
      | tar -xz -C /opt \
 && ln -s "/opt/canton-open-source-${CANTON_VERSION}" /opt/canton
WORKDIR /work
COPY infra/ ./infra/
ENTRYPOINT ["/opt/canton/bin/canton"]

# ---------------------------------------------------------------- bench
FROM python:3.12-slim AS bench
WORKDIR /work
COPY bench/ ./bench/
COPY daml/cost-patterns/daml.yaml ./daml/cost-patterns/daml.yaml
COPY --from=dar /src/.daml/dist/ ./daml/cost-patterns/.daml/dist/
# Committed results, used as the baseline by bench/compare.py
COPY results/phase0.json ./results/phase0.json
