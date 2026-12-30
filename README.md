<div align="center">

![MCP Architecture Banner](https://cdn.dida.do/blog/mcp-architecture-(2).png)

# MCP Weather Server

**A production-grade Model Context Protocol server for AI tool discovery and execution.**

[![CI](https://github.com/OumaCavin/mcp-weather-server/actions/workflows/ci.yml/badge.svg)](https://github.com/OumaCavin/mcp-weather-server/actions/workflows/ci.yml)
[![Deploy](https://github.com/OumaCavin/mcp-weather-server/actions/workflows/deploy.yml/badge.svg)](https://github.com/OumaCavin/mcp-weather-server/actions/workflows/deploy.yml)

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Protocol](https://img.shields.io/badge/Protocol-MCP%201.0-7c5cff?style=for-the-badge&logo=modelcontextprotocol&logoColor=white)](https://modelcontextprotocol.io/)
[![Standard](https://img.shields.io/badge/Standard-JSON--RPC%202.0-orange?style=for-the-badge)](https://www.jsonrpc.org/specification)
[![Vercel](https://img.shields.io/badge/Vercel-Serverless-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://vercel.com/)
[![License](https://img.shields.io/badge/License-MIT-34d399?style=for-the-badge)](LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/OumaCavin/mcp-weather-server?style=for-the-badge&logo=github&logoColor=white)](https://github.com/OumaCavin/mcp-weather-server/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/OumaCavin/mcp-weather-server?style=for-the-badge&logo=github&logoColor=white)](https://github.com/OumaCavin/mcp-weather-server/network/members)
[![Last Commit](https://img.shields.io/github/last-commit/OumaCavin/mcp-weather-server?style=for-the-badge&logo=github&logoColor=white)](https://github.com/OumaCavin/mcp-weather-server/commits/main)
[![Code Style](https://img.shields.io/badge/code%20style-conventional-7c5cff?style=for-the-badge)](https://www.conventionalcommits.org/)
[![OpenAPI](https://img.shields.io/badge/API-OpenAPI%203.0-34d399?style=for-the-badge&logo=openapi&logoColor=white)](https://mcp-weather-server.vercel.app/api/openapi.json)

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Vercel-37e2ff?style=for-the-badge&logo=vercel&logoColor=black)](https://mcp-weather-server.vercel.app/)
[![Edge Demo](https://img.shields.io/badge/Edge%20Demo-CDN-7c5cff?style=for-the-badge)](https://jmoubsijpq20c.space.mcode.io/)
[![Health](https://img.shields.io/badge/health-live-34d399?style=for-the-badge)](https://mcp-weather-server.vercel.app/api/health)

</div>

---

## Live deployments

| Surface | URL | What it is |
| --- | --- | --- |
| **Production** | [mcp-weather-server.vercel.app](https://mcp-weather-server.vercel.app/) | Serverless Python function with the REST API and the full web console |
| **Edge / CDN** | [jmoubsijpq20c.space.mcode.io](https://jmoubsijpq20c.space.mcode.io/) | Static build of the same console, served from a global CDN against the production API |
| **Local** | `http://localhost:5000` | The identical stack running on your own machine |

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/OumaCavin/mcp-weather-server&project-name=mcp-weather-server&repo-name=mcp-weather-server)

---

## Screenshots

The images below were captured from the live production deployment with a headless browser, so they show the real interface talking to the real API.

### Console

![MCP Weather Server console](docs/screenshots/vercel-01-hero.png)

### Tool catalogue loaded from the live API

![Tool catalogue](docs/screenshots/vercel-02-tool-catalogue.png)

### A real tool execution with the response inspector

![Tool execution](docs/screenshots/vercel-03-execution.png)

### Raw request console

![Raw request console](docs/screenshots/vercel-04-raw-console.png)

### Light theme and the responsive layout

| Light theme | Mobile |
| --- | --- |
| ![Light theme](docs/screenshots/vercel-06-light-theme.png) | ![Mobile layout](docs/screenshots/vercel-07-mobile.png) |

### Edge deployment (same interface, CDN hosted)

![Edge deployment](docs/screenshots/edge-01-hero.png)

The complete capture set, including the full page views, lives in [`docs/screenshots/`](docs/screenshots).

---

## Table of contents

- [Live deployments](#live-deployments)
- [Screenshots](#screenshots)
- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Tools](#tools)
- [API reference](#api-reference)
- [Getting started](#getting-started)
- [Testing](#testing)
- [Project structure](#project-structure)
- [CI/CD](#cicd)
- [Deployment](#deployment)
- [Security](#security)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgements](#acknowledgements)

---

## Overview

A **Model Context Protocol (MCP)** server that lets AI models and agents discover and execute external tools over a standard, predictable protocol. This project implements the **server** side of MCP and fronts it with a clean REST gateway so the same tools can be driven from a browser, from an MCP client over stdio, or from any HTTP caller.

Three tools ship in the box:

| Tool | Type | Purpose |
| --- | --- | --- |
| `get_weather` | weather | Current conditions for any location, live from OpenWeatherMap or simulated in demo mode |
| `calculate` | calculator | Arithmetic evaluation restricted to a strict character allow-list |
| `process_text` | text processor | Uppercase, lowercase, reverse and length transformations |

### What is MCP?

MCP is a standardized specification for connecting AI applications to external tools and services. The protocol is built on JSON-RPC 2.0 and separates *discovery* from *execution*:

1. **Discover** - the client asks which tools exist and receives their JSON schemas.
2. **Execute** - the client calls a tool with arguments and receives a structured result.

### How MCP works

```mermaid
sequenceDiagram
    autonumber
    participant AI as AI Model / MCP Client
    participant S as MCP Server
    participant T as Tool Registry
    participant X as External API

    AI->>S: initialize + capabilities
    S-->>AI: server capabilities and protocol version
    AI->>S: tools/list
    S->>T: read registered tools
    T-->>S: tool names and input schemas
    S-->>AI: tool catalogue with JSON schemas
    AI->>S: tools/call get_weather
    S->>T: validate arguments against the schema
    T->>X: live request or demo fallback
    X-->>T: conditions or error status
    T-->>S: ToolResult
    S-->>AI: execution envelope with success flag
```

The raw protocol source for this repository is available as a standalone Mermaid file:
[`docs/diagrams/request-lifecycle.mmd`](docs/diagrams/request-lifecycle.mmd).

---

## Features

- **Tool discovery** - a single catalogue endpoint that describes every tool and its input schema.
- **Tool execution** - one execution endpoint with consistent envelopes and error semantics.
- **Two transports** - JSON-RPC 2.0 over stdio for MCP clients, REST over HTTP for everything else.
- **Live and demo weather** - real OpenWeatherMap data when `WEATHER_API_KEY` is set, clearly labelled simulated data when it is not.
- **Interactive console** - a responsive, accessible web interface with live health, latency, tool forms, a response inspector and a raw request console.
- **Structured errors** - one error shape for 400, 404, 405, 500 and 503 responses, plus tool-level failures inside the envelope.
- **Observability** - correlation ids and response timing headers on every request, with structured logging.
- **CORS ready** - the API is callable from the static edge deployment and from any origin you allow.
- **One source of truth** - the browser interface lives in `ui_template.py`; the Flask app and the static build render the same markup, and CI proves they never drift.
- **Zero build step** - pure Python standard library plus Flask, so the project clones and runs anywhere.

---

## Architecture

### System architecture

```mermaid
flowchart TB
    Client["MCP Client<br/>Claude Desktop, IDE agents, custom hosts"]
    Browser["Browser<br/>Human operator"]

    subgraph Edge["Edge Layer"]
        Console["Web Console<br/>ui_template.py<br/>served by Flask"]
        Static["Static Build<br/>dist/index.html<br/>edge CDN"]
    end

    subgraph Runtime["Serverless Runtime - Vercel Functions"]
        Gateway["HTTP Gateway<br/>web_server.py<br/>validation, CORS, request ids"]
        Core["MCP Core<br/>mcp_server.py<br/>discovery and execution"]
        Registry["Tool Registry<br/>get_weather, calculate, process_text"]
        Transport["Stdio Transport<br/>JSON-RPC 2.0 over stdin and stdout"]
    end

    subgraph External["External Services"]
        OWM["OpenWeatherMap<br/>Current Weather API"]
    end

    Client -->|"JSON-RPC 2.0 over stdio"| Transport
    Transport --> Core
    Browser --> Console
    Browser --> Static
    Console -->|"GET /api/discover<br/>POST /api/execute"| Gateway
    Static -->|"REST over CORS"| Gateway
    Gateway --> Core
    Core --> Registry
    Registry -->|"live mode only"| OWM
    OWM -->|"conditions or error status"| Registry
```

### Component architecture

```mermaid
flowchart LR
    subgraph WebServer["web_server.py - HTTP Gateway"]
        Before["before_request<br/>request id, timer"]
        After["after_request<br/>CORS, timing headers"]
        Routes["Route handlers<br/>index, discover, execute, health, info, openapi"]
        Errors["Error handlers<br/>404, 405, 500, exception"]
        Guard["require_server decorator<br/>503 when the core is down"]
    end

    subgraph MCPServer["mcp_server.py - MCP Core"]
        Handle["handle_request<br/>action router"]
        Response["create_response<br/>standard envelope"]
        Server["MCPServer<br/>dispatch and transactions"]
        Tools["Tool and ToolResult<br/>dataclasses"]
        Tx["api_transaction<br/>context manager"]
        Weather["Weather handler<br/>live and demo modes"]
        Calc["Calculator handler<br/>allow-listed characters"]
        Text["Text handler<br/>case, reverse, length"]
    end

    subgraph Shared["Shared Assets"]
        Template["ui_template.py<br/>single UI source"]
        Build["build_site.py<br/>static renderer"]
        Tests["test_client.py<br/>41 checks"]
    end

    Before --> Routes
    Routes --> Guard
    Guard --> Handle
    Handle --> Response
    Handle --> Server
    Server --> Tools
    Server --> Tx
    Tx --> Weather
    Server --> Calc
    Server --> Text
    After --> Errors
    Template --> Build
    Template --> Tests
```

### Request lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as Web Console
    participant GW as HTTP Gateway
    participant MCP as MCP Core
    participant API as OpenWeatherMap

    User->>UI: Choose a location and run get_weather
    UI->>GW: POST /api/execute with tool and arguments
    GW->>GW: Validate JSON body, tool name, argument types
    GW->>MCP: execute_tool(get_weather, arguments)
    MCP->>MCP: Open transaction context and dispatch to handler
    alt WEATHER_API_KEY is configured
        MCP->>API: GET /data/2.5/weather with q and units
        API-->>MCP: 200 current conditions
    else No API key is configured
        MCP-->>MCP: Build demo payload with mode=demo
    end
    MCP-->>GW: ToolResult with success flag
    GW-->>UI: 200 JSON envelope with X-Request-Id and timing
    UI-->>User: Render result, highlight JSON, show latency
```

### Tool execution flow

```mermaid
flowchart TD
    Start(["Tool request arrives"]) --> Validate["Validate request body and arguments"]
    Validate -->|"invalid"| BadRequest["400 Invalid request<br/>JSON envelope with message"]
    Validate -->|"valid"| Lookup["Look up tool in the registry"]
    Lookup -->|"unknown tool"| NotFound["Error envelope<br/>available tools listed"]
    Lookup -->|"found"| Handler["Run the tool handler inside a transaction"]
    Handler --> CalcCheck{"Tool type"}
    CalcCheck -->|"calculator"| Allow["Allow-list digits and operators"]
    Allow -->|"rejected characters"| ToolError["ValueError<br/>surfaced as a tool error"]
    Allow -->|"accepted"| Eval["Evaluate expression"]
    Eval -->|"division by zero"| ToolError
    Eval -->|"valid"| Result["ToolResult success"]
    CalcCheck -->|"weather"| Fetch["Call OpenWeatherMap or build demo data"]
    Fetch -->|"HTTP 401, 404, 429, 500, 503"| ApiError["Map status code to a readable message"]
    ApiError --> ToolError
    Fetch -->|"success"| Result
    CalcCheck -->|"text processor"| Transform["Apply the requested transformation"]
    Transform --> Result
    Result --> Envelope["Wrap in the standard response envelope"]
    ToolError --> Envelope
    NotFound --> Envelope
    BadRequest --> Envelope
    Envelope --> End(["Return JSON to the caller"])
```

### Deployment topology

```mermaid
flowchart TB
    Dev["Developer workstation<br/>python web_server.py"]
    GitHub["GitHub<br/>OumaCavin/mcp-weather-server<br/>branch main"]

    subgraph Actions["GitHub Actions"]
        CI["CI workflow<br/>tests on Python 3.9, 3.11, 3.12, 3.13<br/>hygiene gates"]
        CD["Deploy workflow<br/>Vercel CLI build and deploy"]
    end

    subgraph Vercel["Vercel Platform"]
        Func["Python Function<br/>web_server.py as WSGI app"]
        Edge1["Edge network<br/>TLS, compression, caching"]
    end

    subgraph CDN["Edge CDN"]
        Static["Static site<br/>dist/index.html"]
    end

    OWM["OpenWeatherMap"]
    User["End user"]

    Dev -->|"git push"| GitHub
    GitHub --> CI
    GitHub --> CD
    CD -->|"vercel deploy --prebuilt"| Func
    Func --> Edge1
    Edge1 -->|"REST API and console"| User
    GitHub -->|"static build"| Static
    Static -->|"CORS calls to the production API"| Edge1
    Func -->|"live mode only"| OWM
```

### CI/CD pipeline

```mermaid
flowchart LR
    Push(["Push or pull request to main"]) --> Verify["CI - verify job"]
    Push --> Hygiene["CI - hygiene job"]
    Verify --> Compile["Byte-compile modules"]
    Compile --> Sync["Verify dist matches the shared template"]
    Sync --> Tests["Run the 41 test suite checks"]
    Hygiene --> Lang["Reject non English content"]
    Lang --> Secret["Reject embedded access tokens"]
    Secret --> Conv["Enforce conventional commit messages"]
    Conv --> Ident["Enforce the OumaCavin commit identity"]
    Tests --> Gate{"All checks green"}
    Ident --> Gate
    Gate -->|"no"| Block(["Pull request cannot merge"])
    Gate -->|"yes"| Deploy{"Vercel credentials present"}
    Deploy -->|"yes"| Pull["vercel pull project settings"]
    Pull --> Build["vercel build"]
    Build --> Ship["vercel deploy --prebuilt"]
    Ship --> Check["Poll the deployed health endpoint"]
    Check -->|"healthy"| Done(["Deployment published"])
    Deploy -->|"no"| Skip(["Deployment step skipped with a summary note"])
```

### Error handling

```mermaid
flowchart TD
    Err(["Something failed"]) --> Kind{"Where did it fail"}
    Kind -->|"client input"| Client["400 Invalid request"]
    Kind -->|"unknown endpoint"| NotFound["404 with the list of endpoints"]
    Kind -->|"wrong method"| Method["405 Method not allowed"]
    Kind -->|"MCP core unavailable"| Down["503 Server initialization failed"]
    Kind -->|"tool failure"| Tool["200 envelope with success false"]
    Kind -->|"unexpected"| Fatal["500 Internal server error"]
    Client --> Shape["Uniform JSON shape<br/>error, message, request id"]
    NotFound --> Shape
    Method --> Shape
    Down --> Shape
    Tool --> Shape
    Fatal --> Shape
    Shape --> Log["Structured log with the correlation id"]
    Log --> Client2(["Caller sees a predictable contract"])
```

### Security boundaries

```mermaid
flowchart TB
    subgraph Public["Public Internet - untrusted"]
        User["Browser user"]
        Agent["MCP client agent"]
    end

    subgraph Edge["Edge controls"]
        TLS["TLS termination"]
        Hdr["Security headers<br/>nosniff, DENY frame, referrer policy"]
        CORS["CORS policy<br/>allowed origins and methods"]
    end

    subgraph App["Application boundary"]
        Gateway["HTTP gateway<br/>validates every payload"]
        Core["MCP core<br/>executes only registered tools"]
    end

    subgraph Secrets["Secret boundary"]
        Key["WEATHER_API_KEY<br/>environment variable only"]
        Token["Vercel tokens<br/>GitHub Actions secrets only"]
    end

    External["OpenWeatherMap"]

    User --> TLS --> Hdr --> CORS --> Gateway
    Agent -->|"JSON-RPC over stdio"| Core
    Gateway --> Core
    Core --> Key
    Core --> External
    Gateway --> Token
    Calc["Calculator allow-list<br/>digits and operators only"]
    Core --> Calc
```

### Diagram files

Every diagram above is also published as a raw Mermaid file so it can be rendered outside this README. The files contain pure Mermaid syntax with no Markdown wrappers, no code fences and no headings, which is what GitHub expects from a `.mmd` file.

| Diagram | File |
| --- | --- |
| System architecture | [`docs/diagrams/system-architecture.mmd`](docs/diagrams/system-architecture.mmd) |
| Component architecture | [`docs/diagrams/component-architecture.mmd`](docs/diagrams/component-architecture.mmd) |
| Request lifecycle | [`docs/diagrams/request-lifecycle.mmd`](docs/diagrams/request-lifecycle.mmd) |
| Tool execution flow | [`docs/diagrams/tool-execution.mmd`](docs/diagrams/tool-execution.mmd) |
| Deployment topology | [`docs/diagrams/deployment-topology.mmd`](docs/diagrams/deployment-topology.mmd) |
| CI/CD pipeline | [`docs/diagrams/cicd-pipeline.mmd`](docs/diagrams/cicd-pipeline.mmd) |
| Data flow | [`docs/diagrams/data-flow.mmd`](docs/diagrams/data-flow.mmd) |
| Error handling | [`docs/diagrams/error-handling.mmd`](docs/diagrams/error-handling.mmd) |
| Security boundaries | [`docs/diagrams/security-boundary.mmd`](docs/diagrams/security-boundary.mmd) |
| Project structure | [`docs/diagrams/project-structure.mmd`](docs/diagrams/project-structure.mmd) |

---

## Tools

### `get_weather`

| Parameter | Type | Required | Notes |
| --- | --- | --- | --- |
| `location` | string | yes | City name or location |
| `units` | string | no | `celsius` (default) or `fahrenheit` |

```bash
curl -s -X POST https://mcp-weather-server.vercel.app/api/execute \
  -H 'Content-Type: application/json' \
  -d '{"tool": "get_weather", "arguments": {"location": "Nairobi"}}'
```

With `WEATHER_API_KEY` configured the response carries live conditions. Without it the response is explicitly marked `"mode": "demo"` and says so in the message field - the server never pretends simulated data is real.

### `calculate`

| Parameter | Type | Required | Notes |
| --- | --- | --- | --- |
| `expression` | string | yes | Digits, `+ - * / . ( )` and spaces only |

Division by zero, malformed expressions and any other character are rejected with a readable error instead of a stack trace.

### `process_text`

| Parameter | Type | Required | Notes |
| --- | --- | --- | --- |
| `text` | string | yes | Text to transform |
| `operation` | string | yes | `uppercase`, `lowercase`, `reverse` or `length` |

---

## API reference

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/` | The interactive web console |
| `GET` | `/api/discover` | List every tool with its JSON schema |
| `POST` | `/api/execute` | Execute a tool with arguments |
| `GET` | `/api/health` | Liveness, version, tool count and weather mode |
| `GET` | `/api/info` | Static server metadata |
| `GET` | `/api/openapi.json` | OpenAPI 3.0 description of the API |

Every response carries `X-Request-Id`, `X-Response-Time-Ms` and `X-Server-Version`.

### Discovery

```bash
curl -s https://mcp-weather-server.vercel.app/api/discover
```

```json
{
  "mcpVersion": "1.0",
  "type": "discovery",
  "data": {
    "tools": [
      {
        "name": "get_weather",
        "description": "Get current weather information for a specified location",
        "inputSchema": {
          "type": "object",
          "properties": {
            "location": { "type": "string", "description": "The city name or location to get weather for" },
            "units": { "type": "string", "enum": ["celsius", "fahrenheit"], "default": "celsius" }
          },
          "required": ["location"]
        },
        "toolType": "weather"
      }
    ]
  }
}
```

### Execution

```bash
curl -s -X POST https://mcp-weather-server.vercel.app/api/execute \
  -H 'Content-Type: application/json' \
  -d '{"tool": "calculate", "arguments": {"expression": "(128 * 4) + 96"}}'
```

```json
{
  "mcpVersion": "1.0",
  "type": "execution",
  "data": {
    "success": true,
    "data": { "expression": "(128 * 4) + 96", "result": 608 },
    "error": null
  }
}
```

### Health

```bash
curl -s https://mcp-weather-server.vercel.app/api/health
```

```json
{
  "status": "healthy",
  "server": "MCP Weather Server",
  "version": "2.0.0",
  "mcp_version": "1.0",
  "tools_available": 3,
  "weather_mode": "demo",
  "uptime": "operational",
  "uptime_seconds": 128.4,
  "timestamp": "2026-12-30T21:14:07Z",
  "request_id": "8c41f0a7d2b9"
}
```

### Errors

```json
{
  "error": "Invalid request",
  "message": "The 'tool' field is required and must be a string"
}
```

| Status | When |
| --- | --- |
| `400` | Missing tool name, non-JSON body, or arguments that are not an object |
| `404` | Unknown endpoint (the body lists the available endpoints) |
| `405` | Unsupported HTTP method |
| `500` | Unexpected server error |
| `503` | The MCP core failed to initialise |

Tool-level failures return `200` with `"success": false` and a populated `"error"` field, matching JSON-RPC semantics where the call itself succeeded.

---

## Getting started

### Prerequisites

| Requirement | Version | Notes |
| --- | --- | --- |
| Python | 3.9 or newer | Required for every module |
| pip | Latest | Used to install Flask |
| Git | Any recent version | Required to clone the repository |

```bash
# Ubuntu and Debian
sudo apt update && sudo apt install -y python3 python3-pip python3-venv git

# macOS
brew install python3 git
```

### Clone and set up

```bash
git clone https://github.com/OumaCavin/mcp-weather-server.git
cd mcp-weather-server

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

### Configure the weather API key

Real weather data needs a free [OpenWeatherMap](https://openweathermap.org/api) key:

```bash
export WEATHER_API_KEY=your_api_key_here
```

Without the variable the server runs in demo mode, labels every weather result as simulated and keeps every other tool fully functional.

### Run it

```bash
python web_server.py
```

Open <http://localhost:5000> for the console, or call the API directly:

```bash
curl -s http://localhost:5000/api/health
```

### Use it as an MCP client

The server speaks the **standard Model Context Protocol wire format** - JSON-RPC 2.0 with the `initialize`, `tools/list` and `tools/call` methods - over stdio, one message per line:

```bash
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25"}}' \
  '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
  '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"calculate","arguments":{"expression":"6*7"}}}' \
  | python mcp_server.py
```

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [{ "type": "text", "text": "{\"result\": 42}" }],
    "isError": false,
    "structuredContent": { "expression": "6*7", "result": 42 }
  }
}
```

Register it with any MCP client, for example:

```json
{
  "mcpServers": {
    "mcp-weather-server": {
      "command": "python",
      "args": ["/absolute/path/to/mcp-weather-server/mcp_server.py"]
    }
  }
}
```

The original action based envelope stays supported for backwards compatibility:

```bash
echo '{"action": "discover"}' | python mcp_server.py
```

```json
{
  "mcpVersion": "1.0",
  "type": "discovery",
  "data": { "tools": [ "..." ] }
}
```

### Supported MCP methods

| Method | Result |
| --- | --- |
| `initialize` | Negotiated protocol version, tool capability and server info |
| `notifications/initialized` | Acknowledged without a response, as the specification requires |
| `ping` | Empty result |
| `tools/list` | Every tool with its JSON schema |
| `tools/call` | Tool output as `content`, `isError` and `structuredContent` |
| `resources/list` | Empty list - this server exposes no resources |
| `prompts/list` | Empty list - this server exposes no prompts |

Unknown methods return the JSON-RPC `-32601` error code, and invalid parameters return `-32602`. The same payloads also work over HTTP: `POST /api/execute` with a body that contains a `method` field is handled as a standard MCP request.

---

## Testing

The suite covers four layers: the MCP core, the stdio transport, the HTTP gateway and repository hygiene.

```bash
python test_client.py            # everything, verbose
python -m unittest test_client   # same suite through the standard runner
```

Expected tail of a successful run:

```
Ran 41 tests in 0.85s

OK
```

What it checks:

- **Core** - discovery lists exactly three tools, the calculator computes, division by zero is rejected, unknown characters are refused, the text processor transforms and reports length, weather works in demo mode, an unknown tool fails cleanly.
- **Transport** - discovery, execution, malformed JSON and empty input over the real stdio transport.
- **HTTP** - every route, the validation errors, the JSON 404, CORS and correlation headers.
- **Hygiene** - no prohibited vendor strings, no Chinese characters, no embedded access tokens, the generated site matches the shared template, every commit uses a conventional message and the `OumaCavin` identity, and every Python file compiles.

Regenerate the static build and verify it is in sync:

```bash
python build_site.py           # write dist/index.html
python build_site.py --check   # fail if the committed build is stale
```

---

## Project structure

```mermaid
flowchart TB
    Root["mcp-weather-server/"]
    Root --> Core["mcp_server.py<br/>MCP core, tools, stdio transport"]
    Root --> Web["web_server.py<br/>Flask gateway and API"]
    Root --> Ui["ui_template.py<br/>shared browser interface"]
    Root --> Build["build_site.py<br/>static site generator"]
    Root --> Tests["test_client.py<br/>unittest suite"]
    Root --> Dist["dist/index.html<br/>generated static build"]
    Root --> Config["requirements.txt<br/>vercel.json"]
    Root --> Docs["docs/<br/>diagrams and screenshots"]
    Root --> CI[".github/workflows/<br/>ci.yml and deploy.yml"]
    Ui -->|"rendered by"| Web
    Ui -->|"rendered by"| Build
    Build --> Dist
    Tests -->|"guards"| Core
    Tests -->|"guards"| Web
    Tests -->|"guards"| Dist
```

```text
mcp-weather-server/
├── .github/workflows/
│   ├── ci.yml                 # tests and hygiene gates
│   └── deploy.yml             # Vercel build, deploy and health check
├── docs/
│   ├── diagrams/              # raw Mermaid diagram files
│   └── screenshots/           # captured images of the live app
├── scripts/
│   └── capture_screenshots.py # regenerates the screenshots
├── dist/
│   └── index.html             # generated static build
├── build_site.py              # renders dist/index.html from ui_template.py
├── mcp_server.py              # MCP core, tool registry, stdio transport
├── test_client.py             # the test suite
├── ui_template.py             # the single source of the browser interface
├── vercel.json                # Vercel build and routing configuration
├── web_server.py              # Flask gateway, API and error handling
├── requirements.txt
└── README.md
```

---

## CI/CD

Two GitHub Actions workflows run on every push and pull request to `main`.

**`ci.yml` - always green, no secrets required**

| Job | What it does |
| --- | --- |
| `verify` | Runs on Python 3.9, 3.11, 3.12 and 3.13: byte-compiles every module, checks the generated site matches the shared template and runs the full test suite |
| `hygiene` | Rejects Chinese characters, rejects embedded access tokens, enforces conventional commit messages and enforces the `OumaCavin <cavin.otieno012@gmail.com>` commit identity |

**`deploy.yml` - Vercel deployment**

Pull requests get a preview deployment, pushes to `main` get a production deployment, and the workflow polls `/api/health` on the new deployment until it reports `healthy`.

The deployment job is **gated on credentials**. If the repository has no Vercel secrets the job skips the deployment and writes a summary explaining exactly which secrets to add, instead of failing the run:

| Secret | Where it comes from |
| --- | --- |
| `VERCEL_TOKEN` | A Vercel access token, ideally scoped to this project |
| `VERCEL_ORG_ID` | `orgId` from `.vercel/project.json` after running `vercel link` |
| `VERCEL_PROJECT_ID` | `projectId` from the same file |

Add them under **Settings -> Secrets and variables -> Actions -> New repository secret**.

While those secrets are absent the production deployment is still served automatically by the **Vercel Git integration**, which is why a push to `main` publishes a new build without any extra configuration.

---

## Deployment

### Vercel (recommended)

The repository ships a `vercel.json` that builds `web_server.py` with the `@vercel/python` runtime and routes every path to the Flask app.

1. Import the repository at [vercel.com/new](https://vercel.com/new) using the **Deploy with Vercel** button at the top of this README.
2. Add `WEATHER_API_KEY` as a project environment variable to enable live weather.
3. Every push to `main` deploys automatically.

### Static edge deployment

The console is also published as a static build on a global CDN, calling the production API over CORS:

```bash
python build_site.py                     # renders dist/index.html
python scripts/capture_screenshots.py \
  --url https://mcp-weather-server.vercel.app \
  --out docs/screenshots
```

Because the static build and the Flask app render the same template, they can never drift apart - `python build_site.py --check` fails CI if they ever do.

### Local

```bash
python web_server.py       # http://localhost:5000
```

---

## Security

- The calculator evaluates only digits and `+ - * / . ( )`; every other character is rejected before evaluation.
- No credential is ever embedded in the source tree. The API key lives in `WEATHER_API_KEY` and the deployment tokens live in GitHub Actions secrets.
- Every request is validated before it reaches the MCP core, and errors are logged with a correlation id instead of leaking stack traces.
- The deployment sets `X-Content-Type-Options`, `X-Frame-Options`, `X-XSS-Protection` and `Referrer-Policy` headers.
- The public API is intentionally open and unauthenticated, which suits a demo. Put it behind a gateway with rate limiting and authentication before using it for anything sensitive.

---

## Contributing

1. Fork the repository and create a branch.
2. Install the dependencies and run the suite: `pip install -r requirements.txt && python test_client.py`.
3. Keep every commit conventional: `<type>(<scope>): <description>`.
4. Sign off your commits as `OumaCavin <cavin.otieno012@gmail.com>` - CI enforces this.
5. Keep the codebase in English only, and keep the generated site in sync with `ui_template.py`.
6. Open a pull request. CI runs the full matrix and the hygiene gates before it can merge.

---

## License

<details>
<summary><b>MIT License</b></summary>

```text
MIT License

Copyright (c) 2026 Cavin Otieno

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

</details>

---

## Acknowledgements

- The [Model Context Protocol](https://modelcontextprotocol.io/) specification for the protocol this server implements.
- [OpenWeatherMap](https://openweathermap.org/api) for the live weather data.
- [Flask](https://flask.palletsprojects.com/) and [Vercel](https://vercel.com/) for the runtime and the deployment platform.

**Author:** Cavin Otieno ([@OumaCavin](https://github.com/OumaCavin)) - [cavin.otieno012@gmail.com](mailto:cavin.otieno012@gmail.com)

![Copyright](https://img.shields.io/badge/dynamic/json?url=https://api.github.com/repos/OumaCavin/mcp-weather-server&query=%24.pushed_at&prefix=%C2%A9&suffix=+Cavin+Otieno&color=blue)