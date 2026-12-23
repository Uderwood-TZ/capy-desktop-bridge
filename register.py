"""Register the local Capy bridge using a chosen results directory."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    root = args.output_root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    codex = shutil.which("codex") or shutil.which("codex.exe")
    if not codex:
        parser.error("Codex CLI not found.")
    server = Path(__file__).resolve().parent / "plugins" / "capy" / "server.py"
    subprocess.run([codex, "mcp", "add", "capy", "--env", "CAPY_BRIDGE_ROOT=" + str(root),
                    "--", sys.executable, "-X", "utf8", str(server)], check=True)


if __name__ == "__main__":
    main()
