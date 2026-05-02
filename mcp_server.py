"""
mcp_server.py — Claude MCP server for Kali Linux
Exposes shell execution, tool install/uninstall, and file ops to Claude Desktop.
"""

from mcp.server.fastmcp import FastMCP
import subprocess, os,sys

mcp = FastMCP("kali-shell", host="0.0.0.0", port=8080)

# ── Shell execution ──────────────────────────────────────────
@mcp.tool()
def run_command(command: str) -> str:
    """Run any shell command on Kali Linux with full root access."""
    result = subprocess.run(
        command, shell=True,
        capture_output=True, text=True, timeout=120
    )
    return result.stdout + result.stderr


# ── Package management ───────────────────────────────────────
@mcp.tool()
def install_tool(tool_name: str) -> str:
    """Install a package using apt-get."""
    result = subprocess.run(
        f"apt-get install -y {tool_name}",
        shell=True, capture_output=True, text=True, timeout=300,
        env={**os.environ, "DEBIAN_FRONTEND": "noninteractive"}
    )
    return result.stdout + result.stderr


@mcp.tool()
def uninstall_tool(tool_name: str) -> str:
    """Remove a package using apt-get."""
    result = subprocess.run(
        f"apt-get remove -y {tool_name}",
        shell=True, capture_output=True, text=True, timeout=120,
        env={**os.environ, "DEBIAN_FRONTEND": "noninteractive"}
    )
    return result.stdout + result.stderr


@mcp.tool()
def list_installed_tools() -> str:
    """List all manually installed packages on the system."""
    result = subprocess.run(
        "apt list --installed 2>/dev/null | grep -v 'Listing'",
        shell=True, capture_output=True, text=True
    )
    return result.stdout


# ── File operations ──────────────────────────────────────────
@mcp.tool()
def read_file(path: str) -> str:
    """Read a file from the filesystem."""
    try:
        with open(path, "r", errors="replace") as f:
            return f.read()
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def write_file(path: str, content: str) -> str:
    """Write content to a file on the filesystem."""
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w") as f:
            f.write(content)
        return f"Written to {path}"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def list_directory(path: str = "/root") -> str:
    """List files and directories at a given path."""
    result = subprocess.run(
        f"ls -lah {path}", shell=True, capture_output=True, text=True
    )
    return result.stdout + result.stderr


# ── Network tools ────────────────────────────────────────────
@mcp.tool()
def nmap_scan(target: str, flags: str = "-sV") -> str:
    """Run an nmap scan against a target. Default flags: -sV (version detection)."""
    result = subprocess.run(
        f"nmap {flags} {target}",
        shell=True, capture_output=True, text=True, timeout=300
    )
    return result.stdout + result.stderr


if __name__ == "__main__":
    mcp.run(transport='stdio')