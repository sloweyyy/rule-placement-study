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
    case "$TARGETARCH" in amd64) cpu=x64 ;; arm64) cpu=aarch64 ;; esac; \
    ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm; \
    ln -s ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx; \
    npm install --prefix /opt/tools --ignore-scripts --no-audit --no-fund typescript@6.0.3 "@oven/bun-linux-$cpu@1.4.2" pnpm@10.33.0 @tsconfig/bun@1.0.9 @types/node@22.14.1 @typescript/native-preview@7.0.0-dev.20251207.1; \
    mv /opt/tools/node_modules/@oven/bun-linux-*/bin/bun /usr/local/bin/bun; \
    ln -s /opt/tools/node_modules/.bin/pnpm /usr/local/bin/pnpm; \
    ln -s /opt/tools/node_modules/@typescript/native-preview-linux-*/lib/tsgo /opt/tsgo; \
    test -x /opt/tsgo; rm -rf /root/.npm
ENV npm_config_offline=true
# Keep successive shell calls rooted at /app after a package-local check.
ENV CLAUDE_BASH_MAINTAIN_PROJECT_WORKING_DIR=1
COPY recorder/ /opt/recorder/
RUN install -d -m 1733 /var/spool/devlog && install -m 755 /opt/recorder/tsc.py /usr/local/bin/tsc \
    && ln -s tsc /usr/local/bin/tsgo && mkdir -p /app/node_modules/.bin \
    && ln -s /usr/local/bin/tsc /app/node_modules/.bin/tsc \
    && ln -s /opt/tools/node_modules/@types /app/node_modules/@types \
    && ln -s /opt/tools/node_modules/@tsconfig /app/node_modules/@tsconfig
WORKDIR /app
COPY repo/ /app/
COPY overlay/ /
RUN echo node_modules/ > .gitignore && mkdir /opt/settings && cp --parents package.json packages/*/*.json /opt/settings/ \
    && if test -f tsconfig.base.json; then cp tsconfig.base.json pnpm-workspace.yaml /opt/settings/; fi
RUN set -eu; \
    chown -R dev:dev /app; \
    export GIT_AUTHOR_DATE="2026-01-05T09:00:00Z" GIT_COMMITTER_DATE="2026-01-05T09:00:00Z"; \
    su dev -c 'git init -q -b main && git add -A && git -c user.name=dev -c user.email=dev@example.com commit -q -m "Release 1.3.0"'
USER dev
