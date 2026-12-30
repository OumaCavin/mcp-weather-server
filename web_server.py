#!/usr/bin/env python3
"""
MCP Web Server - HTTP gateway for the MCP Weather Server
Author: Cavin Otieno
License: MIT

Exposes the Model Context Protocol core over HTTP:

    GET  /                 Web console (rendered from ui_template.py)
    GET  /api/discover     List every tool exposed by the server
    POST /api/execute      Execute a tool with the supplied arguments
    GET  /api/health       Liveness and runtime metadata
    GET  /api/info         Static server metadata
    GET  /api/openapi.json OpenAPI description of the public API

The module exposes a module level "app" object so it can be served by any
WSGI host, including the serverless runtime used for the production
deployment.
"""

import json
import logging
import os
import time
import uuid
from functools import wraps

from flask import Flask, Response, jsonify, request

from mcp_server import MCPServer, create_response, handle_mcp_request, handle_request
from ui_template import API_BASE_PLACEHOLDER, UI_HTML

APP_VERSION = "2.0.0"
MCP_VERSION = "1.0"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("MCPWebServer")

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

STARTED_AT = time.time()

# The MCP core is created once and shared by every request.
try:
    server = MCPServer()
    logger.info("MCP server initialised with %d tools", len(server.tools))
except Exception as exc:  # pragma: no cover - defensive, only on import failure
    logger.error("Failed to initialise MCP server: %s", exc)
    server = None


def weather_mode() -> str:
    """Return "live" when an OpenWeatherMap key is configured, otherwise "demo"."""
    key = os.environ.get("WEATHER_API_KEY", "")
    return "live" if key and key != "YOUR_API_KEY_HERE" else "demo"


def require_server(func):
    """Reject requests with 503 when the MCP core failed to initialise."""
    @wraps(func)
    def decorated(*args, **kwargs):
        if server is None:
            logger.error("Request received while the MCP server is unavailable")
            return jsonify({
                "error": "Server initialization failed",
                "message": "The MCP core is not available. Check the server logs."
            }), 503
        return func(*args, **kwargs)
    return decorated


@app.before_request
def begin_request():
    """Attach a correlation id and start the response timer."""
    request.environ["request_id"] = request.headers.get("X-Request-Id") or uuid.uuid4().hex[:12]
    request.environ["started_at"] = time.perf_counter()


@app.after_request
def finish_request(response: Response) -> Response:
    """Add CORS, correlation and timing headers to every response."""
    request_id = request.environ.get("request_id", "")
    started_at = request.environ.get("started_at")
    elapsed = (time.perf_counter() - started_at) * 1000 if started_at else 0.0

    # The static edge deployment calls this API from another origin.
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Accept, X-Request-Id"
    response.headers["Access-Control-Max-Age"] = "600"
    response.headers["Access-Control-Expose-Headers"] = "X-Request-Id, X-Response-Time-Ms, X-Server-Version"
    response.headers["X-Request-Id"] = request_id
    response.headers["X-Response-Time-Ms"] = f"{elapsed:.1f}"
    response.headers["X-Server-Version"] = APP_VERSION
    return response


@app.route("/", methods=["GET"])
def index():
    """Serve the interactive web console."""
    return Response(UI_HTML.replace(API_BASE_PLACEHOLDER, ""), mimetype="text/html")


@app.route("/favicon.ico", methods=["GET"])
def favicon():
    """Return an empty favicon so browsers stop requesting a missing file."""
    return Response(status=204)


@app.route("/api/discover", methods=["GET"])
@require_server
def discover():
    """List every tool registered on the MCP server."""
    logger.info("Tool discovery requested")
    try:
        response = handle_request({"action": "discover"}, server)
        return jsonify(response)
    except Exception as exc:
        logger.error("Tool discovery failed: %s", exc)
        return jsonify({"error": "Discovery failed", "message": str(exc)}), 500


@app.route("/api/execute", methods=["POST"])
@require_server
def execute():
    """Execute a tool using the supplied arguments."""
    logger.info("Tool execution requested")
    if not request.is_json:
        return jsonify({
            "error": "Invalid request",
            "message": "Content-Type must be application/json"
        }), 400

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not payload:
        return jsonify({
            "error": "Invalid request",
            "message": "A JSON object body is required"
        }), 400

    # A standard Model Context Protocol request can be posted here as well.
    if payload.get("method"):
        response = handle_mcp_request(payload, server)
        if response is None:
            return jsonify({"status": "notification received"}), 202
        return jsonify(response)

    tool_name = payload.get("tool")
    if not tool_name or not isinstance(tool_name, str):
        return jsonify({
            "error": "Invalid request",
            "message": "The 'tool' field is required and must be a string"
        }), 400

    arguments = payload.get("arguments", {})
    if arguments is None:
        arguments = {}
    if not isinstance(arguments, dict):
        return jsonify({
            "error": "Invalid request",
            "message": "Arguments must be an object/dictionary"
        }), 400

    request_data = {
        "action": "execute",
        "payload": {"tool": tool_name, "arguments": arguments}
    }

    try:
        response = handle_request(request_data, server)
        return jsonify(response)
    except Exception as exc:
        logger.error("Tool execution failed: %s", exc)
        return jsonify({"error": "Execution failed", "message": str(exc)}), 500


@app.route("/api/health", methods=["GET"])
@require_server
def health():
    """Report liveness, version and runtime mode."""
    logger.info("Health check requested")
    try:
        tools = server.discover_tools()
        return jsonify({
            "status": "healthy",
            "server": "MCP Weather Server",
            "version": APP_VERSION,
            "mcp_version": MCP_VERSION,
            "tools_available": len(tools),
            "weather_mode": weather_mode(),
            "uptime": "operational",
            "uptime_seconds": round(time.time() - STARTED_AT, 3),
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "request_id": request.environ.get("request_id", "")
        })
    except Exception as exc:
        logger.error("Health check failed: %s", exc)
        return jsonify({
            "status": "unhealthy",
            "server": "MCP Weather Server",
            "version": APP_VERSION,
            "error": str(exc)
        }), 503


@app.route("/api/info", methods=["GET"])
def info():
    """Return static metadata about the server and its tool catalogue."""
    tools = server.discover_tools() if server else []
    return jsonify({
        "name": "MCP Weather Server",
        "version": APP_VERSION,
        "mcp_version": MCP_VERSION,
        "author": "Cavin Otieno",
        "license": "MIT",
        "repository": "https://github.com/OumaCavin/mcp-weather-server",
        "transport": "stdio (JSON-RPC 2.0) and HTTP",
        "tools": [tool["name"] for tool in tools],
        "weather_mode": weather_mode()
    })


@app.route("/api/openapi.json", methods=["GET"])
def openapi():
    """Publish an OpenAPI description of the public API."""
    return jsonify({
        "openapi": "3.0.3",
        "info": {
            "title": "MCP Weather Server API",
            "version": APP_VERSION,
            "description": "HTTP gateway for the Model Context Protocol tool server.",
            "contact": {"name": "Cavin Otieno", "url": "https://github.com/OumaCavin"}
        },
        "servers": [{"url": "/", "description": "Current deployment"}],
        "paths": {
            "/api/discover": {
                "get": {
                    "summary": "List every available tool",
                    "responses": {"200": {"description": "Tool catalogue"}}
                }
            },
            "/api/execute": {
                "post": {
                    "summary": "Execute a tool",
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {
                            "type": "object",
                            "required": ["tool"],
                            "properties": {
                                "tool": {"type": "string"},
                                "arguments": {"type": "object"}
                            }
                        }}}
                    },
                    "responses": {
                        "200": {"description": "Execution result"},
                        "400": {"description": "Invalid request"},
                        "500": {"description": "Execution failure"}
                    }
                }
            },
            "/api/health": {
                "get": {
                    "summary": "Liveness and runtime metadata",
                    "responses": {"200": {"description": "Health payload"}}
                }
            }
        }
    })


@app.errorhandler(404)
def not_found(error):
    """Return a helpful JSON body for unknown endpoints."""
    logger.warning("404 for %s", request.path)
    return jsonify({
        "error": "Endpoint not found",
        "message": f"The requested endpoint {request.path} does not exist",
        "available_endpoints": ["/", "/api/discover", "/api/execute", "/api/health", "/api/info", "/api/openapi.json"]
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):
    """Return a helpful JSON body for unsupported methods."""
    logger.warning("405 for %s", request.path)
    return jsonify({
        "error": "Method not allowed",
        "message": f"{request.method} is not supported for {request.path}"
    }), 405


@app.errorhandler(500)
def internal_error(error):
    """Return a safe JSON body for unexpected server errors."""
    logger.error("Internal server error: %s", error)
    return jsonify({
        "error": "Internal server error",
        "message": "An unexpected error occurred. Please try again later."
    }), 500


@app.errorhandler(Exception)
def handle_exception(error):
    """Catch every unhandled exception and return JSON instead of HTML."""
    logger.error("Unhandled exception: %s", error)
    return jsonify({
        "error": "Unhandled exception",
        "message": str(error),
        "request_id": request.environ.get("request_id", "")
    }), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print("MCP Weather Server web console")
    print(f"Listening on http://localhost:{port} (version {APP_VERSION}, weather mode: {weather_mode()})")
    app.run(host="0.0.0.0", port=port, debug=False)
