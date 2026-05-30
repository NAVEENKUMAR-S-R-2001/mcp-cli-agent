#!/usr/bin/env python3
"""
Test script to validate /format and /summarize commands work correctly.
Run this to verify all fixes are working.
"""

import asyncio
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def test_imports():
    """Test that all modules import correctly."""
    print("[TEST] Testing module imports...")
    try:
        from core.cli_chat import CliChat
        from core.chat import Chat
        from mcp_client import MCPClient
        import mcp_server
        print("  [OK] All modules imported successfully")
        return True
    except Exception as e:
        print(f"  [FAIL] Import failed: {e}")
        return False

async def test_mcp_client():
    """Test MCP client can connect and list tools."""
    print("\n[TEST] Testing MCP client...")
    try:
        from mcp_client import MCPClient

        client = MCPClient(
            command="python",
            args=["mcp_server.py"]
        )
        await client.connect()

        # List tools
        tools = await client.list_tools()
        print(f"  [OK] Connected to MCP server")
        print(f"  [OK] Found {len(tools)} tools:")
        for tool in tools:
            print(f"    - {tool.name}: {tool.description}")

        # List prompts
        prompts = await client.list_prompts()
        print(f"  [OK] Found {len(prompts)} prompts:")
        for prompt in prompts:
            print(f"    - {prompt.name}: {prompt.description}")

        # List documents
        docs = await client.read_resource("docs://documents")
        print(f"  [OK] Found {len(docs)} documents:")
        for doc in docs:
            print(f"    - {doc}")

        await client.cleanup()
        return True
    except Exception as e:
        print(f"  [FAIL] MCP test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_prompt_fetching():
    """Test fetching prompts from MCP server."""
    print("\n[TEST] Testing prompt fetching...")
    try:
        from mcp_client import MCPClient

        client = MCPClient(
            command="python",
            args=["mcp_server.py"]
        )
        await client.connect()

        # Test format prompt
        format_messages = await client.get_prompt("format", {"doc_id": "report.pdf"})
        print(f"  [OK] Format prompt fetched ({len(format_messages)} messages)")

        # Test summarize prompt
        summarize_messages = await client.get_prompt("summarize", {"doc_id": "report.pdf"})
        print(f"  [OK] Summarize prompt fetched ({len(summarize_messages)} messages)")

        # Test document fetching
        doc_content = await client.read_resource("docs://documents/report.pdf")
        print(f"  [OK] Document content fetched: {doc_content[:50]}...")

        await client.cleanup()
        return True
    except Exception as e:
        print(f"  [FAIL] Prompt fetching failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Run all tests."""
    print("=" * 60)
    print("Testing /format and /summarize Command Fixes")
    print("=" * 60)

    results = []

    # Test 1: Imports
    results.append(("Module Imports", await test_imports()))

    # Test 2: MCP Client
    results.append(("MCP Client Connection", await test_mcp_client()))

    # Test 3: Prompt Fetching
    results.append(("Prompt Fetching", await test_prompt_fetching()))

    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "PASSED" if result else "FAILED"
        symbol = "[OK]" if result else "[FAIL]"
        print(f"{symbol} {test_name}: {status}")

    print("\n" + "=" * 60)
    print(f"Results: {passed}/{total} tests passed")

    if passed == total:
        print("\n[OK] All tests passed! The /format and /summarize commands should work.")
        print("\nYou can now run:")
        print("  python main.py")
        print("\nAnd try commands like:")
        print("  > /format report.pdf")
        print("  > /summarize financials.docx")
    else:
        print("\n[FAIL] Some tests failed. Check the errors above.")

    print("=" * 60)

if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    asyncio.run(main())

