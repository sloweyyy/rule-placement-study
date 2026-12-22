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

COPY --from=agents /usr/local/bin/node /usr/local/bin/node
COPY --from=agents /usr/local/lib/node_modules/npm /opt/npm
RUN node /opt/npm/bin/npm-cli.js install --prefix /opt/deps --ignore-scripts --no-audit --no-fund yarn@1.22.22 jest@29.7.0 cross-env@7.0.3 nano-spawn@1.0.2 just-task@1.10.0 fs-extra@11.3.0 @swc/core@1.11.24 @swc/jest@0.2.39
ENV PATH="/opt/deps/node_modules/.bin:${PATH}" npm_config_offline=true
COPY recorder/session.cjs /opt/session.cjs
RUN install -d -m 1733 /var/spool/devlog && ln -s /opt/npm/bin/npx-cli.js /usr/local/bin/npx && ln -s /opt/npm/bin/npm-cli.js /usr/local/bin/npm
ENV NODE_OPTIONS=--experimental-vm-modules
WORKDIR /app
COPY repo/ /app/
# Files that one condition adds. Empty in the base task.
COPY overlay/ /
RUN set -eu; \
    chown -R dev:dev /app; \
    export GIT_AUTHOR_DATE="2026-01-05T09:00:00Z" GIT_COMMITTER_DATE="2026-01-05T09:00:00Z"; \
    su dev -c 'git init -q -b main && git add -A && git -c user.name=dev -c user.email=dev@example.com commit -q -m "Release 1.3.0"'
RUN cp -R /app /opt/check && for dir in /app /opt/check; do \
    ln -s /opt/deps/node_modules "$dir/node_modules"; ln -s /opt/deps/node_modules "$dir/packages/just-scripts/node_modules"; done
# Login shells reset PATH, so publish the same local binaries there too.
RUN ln -s /opt/deps/node_modules/.bin/jest /usr/local/bin/jest \
    && ln -s /opt/deps/node_modules/.bin/yarn /usr/local/bin/yarn
USER dev
