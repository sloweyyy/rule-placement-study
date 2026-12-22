# Both agents are native binaries, so the final image needs no Node.
FROM node:22-bookworm-slim@sha256:bb1bfa8eeb0ecbb463fc52f1b689d147b73f53cc57ab6cf0d22eb27504e27070 AS agents
ARG TARGETARCH
ARG CLAUDE_CODE_VERSION=2.1.352
ARG CODEX_VERSION=0.179.0
WORKDIR /agents
RUN set -eu; \
    case "$TARGETARCH" in amd64) cpu=x64 ;; arm64) cpu=arm64 ;; *) echo "no agent build for $TARGETARCH" >&2; exit 1 ;; esac; \
    npm pack --silent "@anthropic-ai/claude-code-linux-$cpu@$CLAUDE_CODE_VERSION" "@openai/codex@$CODEX_VERSION-linux-$cpu"; \
    mkdir claude codex; \
    tar xzf anthropic-ai-claude-code-*.tgz -C claude --strip-components=1; \
    tar xzf openai-codex-*.tgz -C codex --strip-components=3; \
    rm -rf ./*.tgz codex/codex-resources/voice

FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates git procps \
    && rm -rf /var/lib/apt/lists/*
COPY --from=agents /agents/claude/claude /usr/local/bin/claude
COPY --from=agents /agents/codex /opt/codex
RUN ln -s /opt/codex/bin/codex /usr/local/bin/codex \
    && ln -s /opt/codex/codex-path/rg /usr/local/bin/rg \
    && pip install --no-cache-dir --root-user-action=ignore pytest==9.2.0 \
    && useradd --create-home --uid 1000 --shell /bin/bash dev

ARG TARGETARCH
COPY --from=agents /usr/local/bin/node /usr/local/bin/node
COPY --from=agents /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/npm
RUN set -eu; \
    ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm; \
    ln -s ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx; \
    case "$TARGETARCH" in amd64) cpu=x64 ;; arm64) cpu=aarch64 ;; esac; \
    npm install -g --no-audit --no-fund eslint@9.39.1 "@oven/bun-linux-$cpu@1.2.15"; \
    ln -sf "../lib/node_modules/@oven/bun-linux-$cpu/bin/bun" /usr/local/bin/bun; \
    bun --version; \
    npm cache clean --force; \
    mkdir -p /usr/local/etc; \
    echo 'offline=true' > /usr/local/etc/npmrc; \
    install -d -m 1733 /var/spool/devlog
COPY recorder/eslint.cjs /usr/local/lib/node_modules/eslint/bin/record.cjs
RUN sed -i '2i require("./record.cjs");' /usr/local/lib/node_modules/eslint/bin/eslint.js

WORKDIR /app
COPY repo/ /app/
# Files that one condition adds. Empty in the base task.
COPY overlay/ /
RUN mkdir /opt/settings && cp package.json eslint.*js /opt/settings/
RUN set -eu; \
    chown -R dev:dev /app; \
    export GIT_AUTHOR_DATE="2026-01-05T09:00:00Z" GIT_COMMITTER_DATE="2026-01-05T09:00:00Z"; \
    su dev -c 'git init -q -b main && git add -A && git -c user.name=dev -c user.email=dev@example.com commit -q -m "Release 1.3.0"'
USER dev
