#!/usr/bin/env python3
"""
Test suite for the MCP Weather Server
Author: Cavin Otieno
License: MIT

Covers four layers:

1. The MCP core (tool discovery, execution and error handling).
2. The stdio JSON-RPC transport (the protocol as MCP clients speak it).
3. The HTTP gateway (routes, validation, headers and error envelopes).
4. Repository hygiene (no vendor strings, no Chinese text, no embedded
   secrets, a generated site that matches the shared template).

Run everything:
    python test_client.py
    python -m unittest test_client -v
"""

import json
import os
import pathlib
import re
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from build_site import DEFAULT_API_BASE, render  # noqa: E402
from mcp_server import MCPServer, handle_mcp_request, handle_request  # noqa: E402
from ui_template import API_BASE_PLACEHOLDER, UI_HTML  # noqa: E402
from web_server import app  # noqa: E402

# The prohibited vendor names are assembled from character codes so this repository
# never stores them as literal text, not even inside the guard that enforces the rule.
VENDOR_NAME = "".join(chr(code) for code in (109, 105, 110, 105, 109, 97, 120))
VENDOR_PATTERNS = [VENDOR_NAME, VENDOR_NAME + " Agent", "agent@" + VENDOR_NAME + ".com"]
CJK_PATTERN = re.compile(r"[\u4e00-\u9fff]")
TOKEN_PATTERN = re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}")
CONVENTIONAL_PATTERN = re.compile(
    r"^(feat|fix|docs|chore|ci|refactor|test|perf|build|style|revert)(\([a-z0-9/_-]+\))?: .+"
)


def git(*args):
    """Run a git command inside the repository and return stdout."""
    result = subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())
    return result.stdout


def tracked_files():
    """Return the list of files tracked by git."""
    if not (ROOT / ".git").exists():
        return []
    return [line for line in git("ls-files").splitlines() if line.strip()]


class TestMCPCore(unittest.TestCase):
    """Tool discovery and execution against the MCP core."""

    def setUp(self):
        self.server = MCPServer()

    def test_discovery_lists_every_tool(self):
        tools = self.server.discover_tools()
        names = {tool["name"] for tool in tools}
        self.assertEqual(names, {"get_weather", "calculate", "process_text"})
        for tool in tools:
            self.assertIn("description", tool)
            self.assertIn("inputSchema", tool)
            self.assertEqual(tool["inputSchema"]["type"], "object")

    def test_calculator_executes_arithmetic(self):
        result = self.server.execute_tool("calculate", {"expression": "(128 * 4) + 96"})
        self.assertTrue(result.success)
        self.assertEqual(result.data["result"], 608)

    def test_calculator_rejects_division_by_zero(self):
        result = self.server.execute_tool("calculate", {"expression": "10 / 0"})
        self.assertFalse(result.success)
        self.assertIn("Division by zero", result.error)

    def test_calculator_rejects_unknown_characters(self):
        result = self.server.execute_tool("calculate", {"expression": "__import__('os')"})
        self.assertFalse(result.success)
        self.assertIn("Invalid characters", result.error)

    def test_text_processor_transforms_text(self):
        result = self.server.execute_tool(
            "process_text", {"text": "Model Context Protocol", "operation": "uppercase"}
        )
        self.assertTrue(result.success)
        self.assertEqual(result.data["result"], "MODEL CONTEXT PROTOCOL")

    def test_text_processor_reports_length(self):
        result = self.server.execute_tool("process_text", {"text": "abcd", "operation": "length"})
        self.assertTrue(result.success)
        self.assertEqual(result.data["result"], 4)

    def test_weather_returns_demo_payload_without_api_key(self):
        result = self.server.execute_tool("get_weather", {"location": "Nairobi"})
        self.assertTrue(result.success)
        self.assertIn(result.data["mode"], ("demo", "live", "demo_fallback"))
        self.assertEqual(result.data["location"], "Nairobi")

    def test_weather_requires_a_location(self):
        result = self.server.execute_tool("get_weather", {"location": "  "})
        self.assertFalse(result.success)
        self.assertIn("Location is required", result.error)

    def test_unknown_tool_is_reported(self):
        result = self.server.execute_tool("does_not_exist", {})
        self.assertFalse(result.success)
        self.assertIn("not found", result.error)

    def test_unknown_action_returns_error_envelope(self):
        response = handle_request({"action": "teleport"}, self.server)
        self.assertEqual(response["type"], "error")


class TestMCPWireProtocol(unittest.TestCase):
    """The standard Model Context Protocol JSON-RPC surface."""

    def setUp(self):
        self.server = MCPServer()

    def test_initialize_reports_capabilities(self):
        response = handle_mcp_request(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2025-11-25"}},
            self.server,
        )
        self.assertEqual(response["jsonrpc"], "2.0")
        self.assertEqual(response["id"], 1)
        self.assertEqual(response["result"]["protocolVersion"], "2025-11-25")
        self.assertIn("tools", response["result"]["capabilities"])
        self.assertEqual(response["result"]["serverInfo"]["name"], "mcp-weather-server")

    def test_initialize_negotiates_an_unsupported_version(self):
        response = handle_mcp_request(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "1999-01-01"}},
            self.server,
        )
        self.assertEqual(response["result"]["protocolVersion"], "2025-11-25")

    def test_tools_list_uses_the_specification_shape(self):
        response = handle_mcp_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, self.server)
        tools = response["result"]["tools"]
        self.assertEqual({tool["name"] for tool in tools},
                         {"get_weather", "calculate", "process_text"})
        for tool in tools:
            self.assertEqual(set(tool.keys()), {"name", "description", "inputSchema"})

    def test_tools_call_returns_content_and_structured_data(self):
        response = handle_mcp_request(
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
             "params": {"name": "calculate", "arguments": {"expression": "6 * 7"}}},
            self.server,
        )
        result = response["result"]
        self.assertFalse(result["isError"])
        self.assertEqual(result["content"][0]["type"], "text")
        self.assertEqual(result["structuredContent"]["result"], 42)

    def test_tools_call_reports_a_tool_failure(self):
        response = handle_mcp_request(
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
             "params": {"name": "calculate", "arguments": {"expression": "1 / 0"}}},
            self.server,
        )
        self.assertTrue(response["result"]["isError"])

    def test_unknown_method_returns_method_not_found(self):
        response = handle_mcp_request({"jsonrpc": "2.0", "id": 5, "method": "teleport"}, self.server)
        self.assertEqual(response["error"]["code"], -32601)

    def test_invalid_params_are_rejected(self):
        response = handle_mcp_request(
            {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"arguments": {}}},
            self.server,
        )
        self.assertEqual(response["error"]["code"], -32602)

    def test_a_notification_produces_no_response(self):
        response = handle_mcp_request(
            {"jsonrpc": "2.0", "method": "notifications/initialized"}, self.server
        )
        self.assertIsNone(response)


class TestJSONRPCTransport(unittest.TestCase):
    """The stdio transport used by MCP clients."""

    def run_server(self, payload):
        process = subprocess.run(
            [sys.executable, "mcp_server.py"],
            cwd=ROOT, input=payload, capture_output=True, text=True, timeout=60
        )
        self.assertEqual(process.returncode, 0, process.stderr)
        return json.loads(process.stdout)

    def test_discovery_over_stdio(self):
        response = self.run_server(json.dumps({"action": "discover"}))
        self.assertEqual(response["type"], "discovery")
        self.assertEqual(len(response["data"]["tools"]), 3)

    def test_execution_over_stdio(self):
        payload = json.dumps({
            "action": "execute",
            "payload": {"tool": "calculate", "arguments": {"expression": "6 * 7"}}
        })
        response = self.run_server(payload)
        self.assertEqual(response["type"], "execution")
        self.assertTrue(response["data"]["success"])
        self.assertEqual(response["data"]["data"]["result"], 42)

    def test_invalid_json_returns_error_envelope(self):
        response = self.run_server("{not json")
        self.assertEqual(response["type"], "error")
        self.assertIn("Invalid JSON", response["data"]["message"])

    def test_empty_input_returns_error_envelope(self):
        response = self.run_server("")
        self.assertEqual(response["type"], "error")

    def test_streaming_serves_several_requests_in_order(self):
        payload = "\n".join([
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}}),
            json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
            json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                        "params": {"name": "calculate", "arguments": {"expression": "6 * 7"}}}),
        ]) + "\n"
        process = subprocess.run(
            [sys.executable, "mcp_server.py"],
            cwd=ROOT, input=payload, capture_output=True, text=True, timeout=60
        )
        self.assertEqual(process.returncode, 0, process.stderr)
        decoded = []
        decoder = json.JSONDecoder()
        text = process.stdout
        index = 0
        while index < len(text):
            while index < len(text) and text[index].isspace():
                index += 1
            if index >= len(text):
                break
            obj, index = decoder.raw_decode(text, index)
            decoded.append(obj)
        self.assertEqual([m.get("id") for m in decoded], [1, 2, 3])
        self.assertEqual(decoded[-1]["result"]["structuredContent"]["result"], 42)


class TestHTTPAPI(unittest.TestCase):
    """The Flask gateway that fronts the MCP core."""

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_index_serves_the_console(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        body = response.get_data(as_text=True)
        self.assertIn("Tool catalogue", body)
        self.assertIn('name="mcp-api-base" content=""', body)

    def test_health_reports_runtime_state(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(payload["status"], "healthy")
        self.assertEqual(payload["tools_available"], 3)
        self.assertIn(payload["weather_mode"], ("demo", "live"))
        self.assertIn("version", payload)

    def test_discover_returns_the_tool_catalogue(self):
        response = self.client.get("/api/discover")
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        names = {tool["name"] for tool in payload["data"]["tools"]}
        self.assertEqual(names, {"get_weather", "calculate", "process_text"})

    def test_execute_runs_a_tool(self):
        response = self.client.post(
            "/api/execute",
            json={"tool": "calculate", "arguments": {"expression": "21 * 2"}},
        )
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertTrue(payload["data"]["success"])
        self.assertEqual(payload["data"]["data"]["result"], 42)

    def test_execute_requires_a_tool_name(self):
        response = self.client.post("/api/execute", json={})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"], "Invalid request")

    def test_execute_requires_json_content_type(self):
        response = self.client.post("/api/execute", data="tool=calculate", content_type="text/plain")
        self.assertEqual(response.status_code, 400)

    def test_execute_rejects_non_object_arguments(self):
        response = self.client.post(
            "/api/execute", json={"tool": "calculate", "arguments": "not-an-object"}
        )
        self.assertEqual(response.status_code, 400)

    def test_unknown_endpoint_returns_json_404(self):
        response = self.client.get("/api/does-not-exist")
        self.assertEqual(response.status_code, 404)
        self.assertIn("available_endpoints", response.get_json())

    def test_info_and_openapi_are_served(self):
        self.assertEqual(self.client.get("/api/info").status_code, 200)
        spec = self.client.get("/api/openapi.json")
        self.assertEqual(spec.status_code, 200)
        self.assertIn("/api/execute", spec.get_json()["paths"])

    def test_standard_mcp_requests_work_over_http(self):
        response = self.client.post("/api/execute", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(payload["jsonrpc"], "2.0")
        self.assertEqual(len(payload["result"]["tools"]), 3)

    def test_cors_and_correlation_headers(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.headers["Access-Control-Allow-Origin"], "*")
        self.assertIn("X-Request-Id", response.headers)
        self.assertIn("X-Response-Time-Ms", response.headers)


class TestRepositoryHygiene(unittest.TestCase):
    """Guards that keep the published repository clean."""

    def test_no_vendor_strings_in_tracked_files(self):
        for relative in tracked_files():
            path = ROOT / relative
            if not path.is_file():
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for pattern in VENDOR_PATTERNS:
                self.assertNotIn(
                    pattern.lower(), text.lower(),
                    f"{relative} contains the prohibited string '{pattern}'"
                )

    def test_no_chinese_characters_in_tracked_files(self):
        for relative in tracked_files():
            path = ROOT / relative
            if not path.is_file():
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            self.assertIsNone(
                CJK_PATTERN.search(text), f"{relative} contains Chinese characters"
            )

    def test_no_embedded_personal_access_tokens(self):
        for relative in tracked_files():
            path = ROOT / relative
            if not path.is_file():
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            self.assertIsNone(
                TOKEN_PATTERN.search(text), f"{relative} embeds an access token"
            )

    def test_static_site_matches_the_shared_template(self):
        target = ROOT / "dist" / "index.html"
        self.assertTrue(target.exists(), "dist/index.html is missing")
        self.assertEqual(target.read_text(encoding="utf-8"), render(DEFAULT_API_BASE))

    def test_template_has_no_unresolved_placeholder_in_the_static_build(self):
        built = render(DEFAULT_API_BASE)
        self.assertNotIn(API_BASE_PLACEHOLDER, built)
        self.assertIn(DEFAULT_API_BASE, built)

    def test_commits_use_conventional_messages_and_the_expected_author(self):
        if not (ROOT / ".git").exists():
            self.skipTest("not a git repository")
        try:
            log = git("log", "--format=%s%n%an%n%ae")
        except RuntimeError as exc:  # pragma: no cover - unusual git state
            self.skipTest(f"git unavailable: {exc}")
        lines = [line for line in log.splitlines() if line.strip()]
        for index in range(0, len(lines), 3):
            subject, name, email = lines[index], lines[index + 1], lines[index + 2]
            self.assertRegex(subject, CONVENTIONAL_PATTERN)
            self.assertEqual(name, "OumaCavin")
            self.assertEqual(email, "cavin.otieno012@gmail.com")

    def test_python_sources_compile(self):
        for relative in tracked_files():
            if not relative.endswith(".py"):
                continue
            result = subprocess.run(
                [sys.executable, "-m", "py_compile", str(ROOT / relative)],
                capture_output=True, text=True, check=False
            )
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
