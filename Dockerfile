# AI Agent Patterns & Guardrails — static dashboard image.
#
# No build step: the app is plain HTML/CSS/JS plus JSON data and markdown
# design docs, served by a tiny stdlib Python server (serve.py). The server is
# needed only because the Design & Architecture tab fetches design/*.md.

# Node.js comes from the official image (multi-stage copy keeps this image
# free of an npm toolchain): the deterministic book builds shell out to
# `node -e` to extract definitions from js/*.js at build time, and the
# deterministic PDFs render through puppeteer (bundled Chromium below).
FROM node:20-slim AS nodebin

FROM python:3.12-slim AS base

LABEL org.opencontainers.image.title="AI Agent Patterns & Guardrails" \
      org.opencontainers.image.description="Interactive dashboard of AI agent design patterns, failure scenarios, live control-flow traces, UML/architecture docs and a guardrail lab." \
      org.opencontainers.image.licenses="MIT"

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8080 \
    HOME=/tmp

WORKDIR /app

# Copy only what the server actually serves, plus the book/expand tooling
# (Bookshelf rebuilds and the Expander's humanized PDFs need these).
COPY serve.py    ./serve.py
COPY index.html  ./index.html
COPY sw.js       ./sw.js
COPY css         ./css
COPY js          ./js
COPY data        ./data
COPY design      ./design
COPY tools       ./tools
COPY inspect_harness ./inspect_harness
COPY requirements.txt ./requirements.txt
COPY package.json package-lock.json ./

# Python deps for the humanized renderer + QA (markdown, playwright, pypdf)
# plus a real Chromium, since the Expander's "render PDF" step prints via
# headless Chrome. Browsers live in /opt (the app user has no $HOME).
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright
COPY --from=nodebin /usr/local/bin/node /usr/local/bin/node
COPY --from=nodebin /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/npm
# Puppeteer (pinned by package-lock.json) lives outside the app tree.
# It drives Playwright's ARM64 Chromium (stable, native) instead of its own
# browser download, which resolves the wrong architecture on this host.
RUN ln -sf /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
 && ln -sf /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx \
 && node --version \
 && mkdir -p /opt/nodelibs \
 && npm install --prefix /opt/nodelibs --no-save "puppeteer@$(node -p "require('./package-lock.json').packages['node_modules/puppeteer'].version")" \
 && chmod -R a+rX /opt/nodelibs \
 && npm cache clean --force \
 && rm -rf /root/.cache /root/.npm
ENV NODE_PATH=/opt/nodelibs/node_modules \
    CHROME_PATH=/opt/chrome
# ESM `import` ignores NODE_PATH, so link puppeteer into the app tree.
RUN mkdir -p /app/node_modules && ln -sfn /opt/nodelibs/node_modules/puppeteer /app/node_modules/puppeteer && \
    chmod -R a+rX /opt/nodelibs
# Debian 13 (trixie) slim no longer ships libatomic.so.1, and Playwright's
# own driver Node needs it just to start — so `install --with-deps` cannot
# self-repair. Install it up front.
RUN apt-get update && apt-get install -y --no-install-recommends libatomic1 \
 && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir -r requirements.txt \
 && pip install --no-cache-dir -r inspect_harness/requirements.txt \
 && pip install --no-cache-dir playwright \
 && python3 -m playwright install --with-deps chromium \
 && rm -rf /root/.cache
# Stable Chrome path for serve.py's CHROME_PATH detection (must run after
# the Playwright browser install above).
RUN CHROME_BIN=$(find /opt/ms-playwright -name chrome -type f | head -n 1) && \
    test -n "$CHROME_BIN" && ln -sf "$CHROME_BIN" /opt/chrome && \
    chmod -R a+rX /opt/ms-playwright && /opt/chrome --version

# Run unprivileged.
RUN useradd --system --uid 10001 --no-create-home --shell /usr/sbin/nologin appuser
USER 10001:10001

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python3 -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/', timeout=3).status == 200 else 1)"

CMD ["python3", "serve.py", "8080"]
