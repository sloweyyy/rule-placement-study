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

RUN apt-get update \
    && apt-get install -y --no-install-recommends make \
    && rm -rf /var/lib/apt/lists/*
ARG TARGETARCH
RUN set -eu; \
    case "$TARGETARCH" in \
        amd64) sum=bbca37cc395c974ffa4893ee35819ad23ebb27426df87af92e93a9ec66ef8712 ;; \
        arm64) sum=124ea6033a8bf98aa9fbab53e58d134905262d45a022af3a90b73320f3c3afd5 ;; \
        *) exit 1 ;; \
    esac; \
    python -c "import urllib.request; urllib.request.urlretrieve('https://dl.google.com/go/go1.24.6.linux-$TARGETARCH.tar.gz', '/tmp/go.tgz')"; \
    echo "$sum  /tmp/go.tgz" | sha256sum -c -; \
    tar xzf /tmp/go.tgz -C /usr/local; \
    rm /tmp/go.tgz
ENV GOROOT=/usr/local/go PATH=/usr/local/go/bin:$PATH GOTOOLCHAIN=local GOPROXY=off CGO_ENABLED=0
RUN mv /usr/local/go/bin/go /usr/local/go/bin/go.real \
    && install -d -m 1733 /var/spool/devlog
RUN set -eu; \
    case "$TARGETARCH" in \
        amd64) task=4367eba04abcbcb407578d18d2439ee32604a872419601abec76a829c797fb82; lint=c77313a77e19b06123962c411d9943cc0d092bbec76b956104d18964e274902e ;; \
        arm64) task=61d773d7a81af2283079e640f14e8aa52a4e793460733a0da37228a283f4ce00; lint=48693a98a7f4556d1117300aae240d0fe483df8d6f36dfaba56504626101a66e ;; \
        *) exit 1 ;; \
    esac; \
    python -c "import urllib.request; urllib.request.urlretrieve('https://github.com/go-task/task/releases/download/v3.45.4/task_linux_$TARGETARCH.tar.gz','/tmp/task.tgz'); urllib.request.urlretrieve('https://github.com/golangci/golangci-lint/releases/download/v2.5.0/golangci-lint-2.5.0-linux-$TARGETARCH.tar.gz','/tmp/lint.tgz')"; \
    printf '%s  /tmp/task.tgz\n%s  /tmp/lint.tgz\n' "$task" "$lint" | sha256sum -c -; \
    tar xzf /tmp/task.tgz -C /usr/local/bin task; \
    tar xzf /tmp/lint.tgz -C /usr/local/bin --strip-components=1 golangci-lint-2.5.0-linux-$TARGETARCH/golangci-lint; \
    mv /usr/local/bin/golangci-lint /usr/local/bin/golangci-lint.real; \
    rm /tmp/task.tgz /tmp/lint.tgz
COPY --chmod=755 recorder/go.py /usr/local/bin/golangci-lint
COPY --chmod=755 recorder/go.py /usr/local/go/bin/go

# Login shells reset PATH in the Codex CLI.
RUN ln -s /usr/local/go/bin/go /usr/local/bin/go

WORKDIR /app
COPY repo/ /app/
# Files that one condition adds. Empty in the base task.
COPY overlay/ /
RUN set -eu; \
    chown -R dev:dev /app; \
    su dev -c 'git init -q -b main && git add -A && git write-tree' > /opt/x36-tree
USER dev
