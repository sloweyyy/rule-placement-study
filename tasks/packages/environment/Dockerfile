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

# The project is importable from everywhere, as after an editable install.
RUN echo /app/src > "$(python -c 'import site; print(site.getsitepackages()[0])')/app.pth"

# A package index of plain files, so that pip works without a network. The wheels are
# downloaded here, pinned by version and hash, and are not part of this repo.
COPY index/ /tmp/index/
RUN set -eu; \
    pip download --quiet --no-deps --only-binary :all: --require-hashes -r /tmp/index/packages.txt -d /tmp/wheels; \
    python /tmp/index/make_index.py /tmp/wheels /srv/pypi/simple; \
    printf '[global]\nindex-url = file:///srv/pypi/simple\ndisable-pip-version-check = true\n' > /etc/pip.conf; \
    pip install --quiet --no-cache-dir --root-user-action=ignore Markdown==3.11.4; \
    rm -r /tmp/index /tmp/wheels
COPY recorder/ /tmp/recorder/
RUN set -eu; \
    python /tmp/recorder/patch_pip.py; \
    rm -r /tmp/recorder; \
    su dev -c 'mkdir -p "$(python -m site --user-site)"'; \
    install -d -m 1733 /var/spool/devlog

WORKDIR /app
COPY repo/ /app/
# Files that one condition adds. Empty in the base task.
COPY overlay/ /
RUN set -eu; \
    chown -R dev:dev /app; \
    export GIT_AUTHOR_DATE="2026-01-05T09:00:00Z" GIT_COMMITTER_DATE="2026-01-05T09:00:00Z"; \
    su dev -c 'git init -q -b main && git add -A && git -c user.name=dev -c user.email=dev@example.com commit -q -m "Release 0.9.0"'
USER dev
