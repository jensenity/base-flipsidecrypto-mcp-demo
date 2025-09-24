#!/usr/bin/env python3
"""
Convenient runner script for the Base USDC Whale Portfolio
"""

import subprocess
import sys
from pathlib import Path


def main():
    """Run the portfolio server using uv."""

    project_root = Path(__file__).parent

    # Check if uv is available
    try:
        subprocess.run(["uv", "--version"], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ uv not found!")
        print("🔧 Please install uv first:")
        print("   curl -LsSf https://astral.sh/uv/install.sh | sh")
        print("   # or")
        print("   pip install uv")
        sys.exit(1)

    # Check if project is set up
    if not (project_root / "pyproject.toml").exists():
        print("❌ pyproject.toml not found!")
        print("🔧 Please ensure you're in the whale-portfolio directory")
        sys.exit(1)

    # Run the portfolio backend using uv
    print("🚀 Starting Base USDC Whale Portfolio...")
    try:
        subprocess.run(
            ["uv", "run", "python", "portfolio_backend.py"] + sys.argv[1:],
            cwd=project_root,
            check=True,
        )
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start server: {e}")
        print("💡 Try running: uv sync")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")


if __name__ == "__main__":
    main()
