#!/usr/bin/env python3
"""
Playwright MCP Server for Claude Code
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add the virtual environment to the path
venv_path = Path(__file__).parent / ".venv" / "Lib" / "site-packages"
sys.path.insert(0, str(venv_path))

try:
    from playwright.sync_api import sync_playwright
except ImportError as e:
    print(f"Error importing playwright: {e}", file=sys.stderr)
    sys.exit(1)

class PlaywrightMCPServer:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.page = None

    def start(self):
        """Start Playwright"""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=True)

    def stop(self):
        """Stop Playwright"""
        if self.page:
            self.page.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()

    def navigate(self, url: str) -> Dict[str, Any]:
        """Navigate to a URL"""
        if not self.browser:
            self.start()
        if self.page:
            self.page.close()
        self.page = self.browser.new_page()
        self.page.goto(url)
        return {
            "title": self.page.title(),
            "url": self.page.url,
            "status": "success"
        }

    def get_content(self) -> Dict[str, Any]:
        """Get page content"""
        if not self.page:
            return {"error": "No page loaded"}
        content = self.page.content()
        return {
            "content": content,
            "status": "success"
        }

    def click_element(self, selector: str) -> Dict[str, Any]:
        """Click an element"""
        if not self.page:
            return {"error": "No page loaded"}
        try:
            self.page.click(selector)
            return {"status": "success"}
        except Exception as e:
            return {"error": str(e)}

    def fill_input(self, selector: str, text: str) -> Dict[str, Any]:
        """Fill input field"""
        if not self.page:
            return {"error": "No page loaded"}
        try:
            self.page.fill(selector, text)
            return {"status": "success"}
        except Exception as e:
            return {"error": str(e)}

    def screenshot(self, path: str = "screenshot.png") -> Dict[str, Any]:
        """Take screenshot"""
        if not self.page:
            return {"error": "No page loaded"}
        try:
            self.page.screenshot(path=path)
            return {"status": "success", "path": path}
        except Exception as e:
            return {"error": str(e)}

    def evaluate(self, script: str) -> Dict[str, Any]:
        """Evaluate JavaScript"""
        if not self.page:
            return {"error": "No page loaded"}
        try:
            result = self.page.evaluate(script)
            return {"result": result, "status": "success"}
        except Exception as e:
            return {"error": str(e)}

def main():
    server = PlaywrightMCPServer()

    # Start the server
    server.start()

    try:
        # Keep the server running
        while True:
            line = sys.stdin.readline()
            if not line:
                break

            try:
                request = json.loads(line)
                method = request.get("method")
                params = request.get("params", {})

                response = {"jsonrpc": "2.0", "id": request.get("id")}

                if method == "navigate":
                    response["result"] = server.navigate(params.get("url", ""))
                elif method == "get_content":
                    response["result"] = server.get_content()
                elif method == "click":
                    response["result"] = server.click_element(params.get("selector", ""))
                elif method == "fill":
                    response["result"] = server.fill_input(
                        params.get("selector", ""),
                        params.get("text", "")
                    )
                elif method == "screenshot":
                    response["result"] = server.screenshot(params.get("path", "screenshot.png"))
                elif method == "evaluate":
                    response["result"] = server.evaluate(params.get("script", ""))
                elif method == "stop":
                    server.stop()
                    response["result"] = {"status": "stopped"}
                else:
                    response["error"] = {"code": -32601, "message": "Method not found"}

                print(json.dumps(response))
                sys.stdout.flush()

            except json.JSONDecodeError:
                error_response = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": "Parse error"}
                }
                print(json.dumps(error_response))
                sys.stdout.flush()
            except Exception as e:
                error_response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "error": {"code": -32603, "message": str(e)}
                }
                print(json.dumps(error_response))
                sys.stdout.flush()

    except KeyboardInterrupt:
        pass
    finally:
        server.stop()

if __name__ == "__main__":
    main()