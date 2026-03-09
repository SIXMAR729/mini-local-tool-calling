#!/usr/bin/env python3
"""
Run the Mini AI Agent.

Usage:
    python run.py
"""
from mini_agent import MiniAgent


def main():
    print("\n" + "=" * 50)
    print("  🚀  Mini Tool-Calling AI Agent")
    print("=" * 50 + "\n")

    agent = MiniAgent()
    agent.run()


if __name__ == "__main__":
    main()
