#==============================================================================================
FROM python:3.12-slim-bookworm AS build

# Install HMMER and the tools to fetch IGBLAST
RUN apt-get update && \
  apt-get install -y --no-install-recommends \
  ca-certificates \
  curl \
  hmmer \
  && \
  apt-get clean && rm -rf /var/lib/apt/lists/*

ENV HMMER_PATH=/usr/bin

#------------------------------------------------------------------
# Install IGBLAST
ARG IGBLAST_VERSION=1.14.0
WORKDIR /opt/software
RUN curl -fsSL https://ftp.ncbi.nih.gov/blast/executables/igblast/release/${IGBLAST_VERSION}/ncbi-igblast-${IGBLAST_VERSION}-x64-linux.tar.gz \
  | tar -xz

ENV IGBLAST_PATH=/opt/software/ncbi-igblast-${IGBLAST_VERSION}/bin
ENV IGDATA=/opt/software/ncbi-igblast-${IGBLAST_VERSION}

# Install Poetry
RUN pip install --no-cache-dir poetry==2.1.3 \
  && poetry config virtualenvs.create false

#------------------------------------------------------------------
# Install proABC-2
WORKDIR /opt/software/proABC-2
COPY . .
RUN poetry install --only main

#==============================================================================================
FROM build AS prod

WORKDIR /data

ENTRYPOINT ["proabc2"]
#==============================================================================================

FROM build AS test

WORKDIR /opt/software/proABC-2

RUN poetry install

ENTRYPOINT [""]

#==============================================================================================
