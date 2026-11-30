# PostgreSQL 17 (Alpine, same base as before) with the pgvector extension for
# the assistant's knowledge base. Keeping the Alpine base means the existing
# postgres_data volume keeps working without a dump/restore.
FROM postgres:17-alpine

ARG PGVECTOR_VERSION=0.8.1

RUN apk add --no-cache --virtual .build-deps git build-base \
  && git clone --depth 1 --branch v${PGVECTOR_VERSION} https://github.com/pgvector/pgvector.git /tmp/pgvector \
  && cd /tmp/pgvector \
  && make with_llvm=no OPTFLAGS="" \
  && make install with_llvm=no \
  && cd / \
  && rm -rf /tmp/pgvector \
  && apk del .build-deps
