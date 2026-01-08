#!/usr/bin/env python3
"""
Test script for Playwright MCP Server
"""

import json
import subprocess
import time
import sys
from pathlib import Path

def test_mcp_server():
    """Test the MCP server functionality"""
    # Path to the MCP server
    server_path = Path(__file__).parent / "playwright_mcp_server.py"
    venv_python = Path(__file__).parent / ".venv" / "Scripts" / "python.exe"

    # Start the server
    process = subprocess.Popen(
        [str(venv_python), str(server_path)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    try:
        # Wait for server to start
        time.sleep(2)

        # Test navigation
        navigate_request = {
            "jsonrpc": "2.0",
            "method": "navigate",
            "params": {"url": "https://www.example.com"},
            "id": 1
        }

        process.stdin.write(json.dumps(navigate_request) + "\n")
        process.stdin.flush()

        # Read response
        response = process.stdout.readline()
        result = json.loads(response)

        print("=== Navigation Test ===")
        print(f"Request: {navigate_request}")
        print(f"Response: {result}")

        if "result" in result and "title" in result["result"]:
            print(f"✓ Navigation successful! Title: {result['result']['title']}")

        # Test getting content
        content_request = {
            "jsonrpc": "2.0",
            "method": "get_content",
            "params": {},
            "id": 2
        }

        process.stdin.write(json.dumps(content_request) + "\n")
        process.stdin.flush()

        response = process.stdout.readline()
        result = json.loads(response)

        print("\n=== Content Test ===")
        print(f"Request: {content_request}")
        print(f"Response: {result}")

        if "result" in result and "content" in result["result"]:
            print(f"✓ Content retrieved successfully! Length: {len(result['result']['content'])} characters")

        # Test JavaScript evaluation
        eval_request = {
            "jsonrpc": "2.0",
            "method": "evaluate",
            "params": {"script": "document.title"},
            "id": 3
        }

        process.stdin.write(json.dumps(eval_request) + "\n")
        process.stdin.flush()

        response = process.stdout.readline()
        result = json.loads(response)

        print("\n=== JavaScript Evaluation Test ===")
        print(f"Request: {eval_request}")
        print(f"Response: {result}")

        if "result" in result and "result" in result["result"]:
            print(f"✓ JavaScript evaluation successful! Result: {result['result']['result']}")

        # Test stopping the server
        stop_request = {
            "jsonrpc": "2.0",
            "method": "stop",
            "params": {},
            "id": 4
        }

        process.stdin.write(json.dumps(stop_request) + "\n")
        process.stdin.flush()

        time.sleep(1)

    except Exception as e:
        print(f"Error during testing: {e}")
    finally:
        # Terminate the process
        process.terminate()
        process.wait(timeout=5)

if __name__ == "__main__":
    test_mcp_server()