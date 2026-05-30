#!/usr/bin/env python3
"""Test runner for main.py with proper error handling."""
import asyncio
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from main import main
    print("[TEST] Starting main.py execution...")

    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    asyncio.run(main())
    print("[TEST] main.py completed successfully")

except Exception as e:
    print(f"[ERROR] Exception occurred: {type(e).__name__}")
    print(f"[ERROR] Message: {str(e)}")
    import traceback
    traceback.print_exc()

