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

RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev make curl && rm -rf /var/lib/apt/lists/*
ENV RUSTUP_HOME=/usr/local/rustup CARGO_NET_OFFLINE=true CARGO_TARGET_DIR=/tmp/build
COPY --from=rust:1.90-bookworm@sha256:3914072ca0c3b8aad871db9169a651ccfce30cf58303e5d6f2db16d1d8a7e58f /usr/local/rustup /usr/local/rustup
COPY --from=rust:1.90-bookworm@sha256:3914072ca0c3b8aad871db9169a651ccfce30cf58303e5d6f2db16d1d8a7e58f /usr/local/cargo/bin/ /usr/local/bin/
RUN set -eu; \
    case "$(uname -m)" in \
      aarch64) sum=53c2e65b61a3736304b3784f1300aaef61fc1538e0b36b7bc7461d4a1c690556 ;; \
      x86_64) sum=de8843f9d4cd72ba7ff3995679536b8a5638ebc8f94848cb988c7549d9dc4e7d ;; \
    esac; \
    curl -fsSL --retry 3 "https://github.com/nextest-rs/nextest/releases/download/cargo-nextest-0.9.100/cargo-nextest-0.9.100-$(uname -m)-unknown-linux-gnu.tar.gz" -o /tmp/n.tgz; \
    echo "$sum  /tmp/n.tgz" | sha256sum -c -; \
    tar xzf /tmp/n.tgz -C /usr/local/bin cargo-nextest && rm /tmp/n.tgz

RUN install -d -m 1733 /var/spool/devlog && mkdir /opt/tools && rm /usr/local/bin/cargo && ln -s /usr/local/bin/rustup /opt/tools/cargo
COPY --chmod=755 recorder/cargo.py /usr/local/bin/cargo
WORKDIR /app
COPY repo/ /app/
COPY overlay/ /
RUN chown -R dev:dev /app && su dev -c 'git init -q -b main && git add -A && git write-tree' > /opt/tree
USER dev
