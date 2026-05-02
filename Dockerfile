# ============================================================
#  Kali Linux — Claude MCP Server
#  Build:   docker build -t kali-mcp .
#  Run:     docker run -d --name kali-mcp -p 8080:8080 kali-mcp
# ============================================================

FROM kalilinux/kali-rolling

# ── Labels ──────────────────────────────────────────────────
LABEL maintainer="you"
LABEL description="Kali Linux with Claude MCP server"

# ── Environment ─────────────────────────────────────────────
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# ── System update + minimal Kali tools ──────────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
    # Python runtime
    python3 \
    python3-pip \
    python3-venv \
    # Core recon / scanning tools
    nmap \
    nikto \
    sqlmap \
    dnsutils \
    whois \
    # WebApp
    gobuster \
    seclists \
    # Networking utils
    net-tools \
    curl \
    wget \
    iputils-ping \
    netcat-traditional \
    # Dev / general
    git \
    vim \
    procps \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# ── Python deps for MCP server ───────────────────────────────
RUN pip3 install --break-system-packages \
    mcp \
    fastapi \
    uvicorn

# ── Copy MCP server script ───────────────────────────────────
WORKDIR /root
COPY mcp_server.py /root/mcp_server.py

# ── Expose MCP port ─────────────────────────────────────────
EXPOSE 8080

# ── Healthcheck ─────────────────────────────────────────────
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8080/ || exit 1

# ── Start MCP server ────────────────────────────────────────
CMD ["python3", "/root/mcp_server.py"]
