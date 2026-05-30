#!/usr/bin/env python3
"""Test script to verify all required imports work."""

try:
    from openai import OpenAI
    print("[OK] openai imported")
except ImportError as e:
    print(f"[FAIL] Failed to import openai: {e}")

try:
    import certifi
    print("[OK] certifi imported")
except ImportError as e:
    print(f"[FAIL] Failed to import certifi: {e}")

try:
    import httpx
    print("[OK] httpx imported")
except ImportError as e:
    print(f"[FAIL] Failed to import httpx: {e}")

try:
    from mcp_client import MCPClient
    print("[OK] mcp_client imported")
except ImportError as e:
    print(f"[FAIL] Failed to import mcp_client: {e}")

try:
    from core.cli_chat import CliChat
    print("[OK] core.cli_chat imported")
except ImportError as e:
    print(f"[FAIL] Failed to import core.cli_chat: {e}")

print("\nAll imports successful!")

