# 🧪 NETCONF & RESTCONF Automation – YANG Model-Driven QA Framework

A test automation framework built with **Python, Pytest, ncclient, and Requests** to validate YANG model-driven network configurations and operational states over **NETCONF (RFC 6241)** and **RESTCONF (RFC 8040)**.

The project uses a containerized YANG server (**notconf**) to simulate a Device Under Test (DUT) and executes the same test suite across NETCONF, RESTCONF (JSON), and RESTCONF (XML) using an extensible multi-vendor architecture, CLI target selection (`--dut-target`), and environment variable support (`DUT_TARGET`).

**Target Environment:** [notconf Containerized NETCONF/RESTCONF Server](https://github.com/notconf/notconf)

---

## 🚀 Technologies and Tools

| Component | Technology |
|---|---|
| Programming Language | Python |
| Test Automation Framework | Pytest |
| NETCONF Client | ncclient |
| RESTCONF Client | Requests |
| Data Modeling Language | YANG (`smart-office.yang`) |
| XML Parsing | lxml |
| Design Patterns | Abstract Base Class (ABC) & Factory Pattern |
| Test Environment | Docker & Docker Compose (`notconf`) |
| Test Reports | pytest-html |
| Logging | Python Logging |

---

## 📂 Project Structure

Below is the organization of the project's main directories and files:

```text
netconf_restconf_automation/
│
├── my-yang-modules/
│   ├── operational/
│   │   └── system-status.xml       # Initial operational datastore state
│   ├── startup/
│   │   └── smart-office.xml        # Initial startup configuration state
│   └── smart-office.yang           # YANG data model definition
│
├── reports/                        # Self-contained HTML test execution reports
│
├── scripts/
│   └── watch.sh                    # Windows Docker volume mount workaround script
│
├── src/
│   ├── core/
│   │   ├── base_dut.py             # Abstract Base Class (contract for all DUTs)
│   │   └── dut_factory.py          # Factory pattern for dynamic DUT instantiation
│   │
│   ├── vendors/
│   │   └── vendor1/                # Supposed vendor named 'vendor1'
│   │       ├── netconf_dut.py      # NETCONF implementation (ncclient + lxml)
│   │       └── restconf_dut.py     # RESTCONF implementation (JSON & XML payloads)
│   └── devices_dut.py              # Device inventory and environment configuration
│
├── tests/
│   ├── vendor1/
│   │   └── test_security_door.py   # Parametrized protocol & lifecycle test suite
│   └── conftest.py                 # CLI/env options, dynamic DUT parametrization, fixtures & hooks
│
├── .gitignore
├── docker-compose.yml              # Container orchestration for the notconf server
├── pytest.ini                      # Pytest settings, custom markers & log formatting
├── README.md
└── requirements.txt                # Python dependencies
```

### Architecture Overview

The framework decouples test logic from transport protocols and vendor-specific implementations:

- **Contract Layer (`BaseDUT`):** Defines a strict interface via Python's `abc` module so all vendor implementations expose consistent methods regardless of the underlying protocol.
- **Protocol Implementations (`NetconfDUT_vendor1` / `RestconfDUT_vendor1`):** Translates high-level test operations into NETCONF RPCs (`get`, `get-config`, `edit-config`) or RESTCONF HTTP methods (`GET`, `PATCH`, `DELETE`) supporting both `application/yang-data+json` and `application/yang-data+xml`.
- **Factory Layer (`dut_factory.py`):** Dynamically instantiates the appropriate DUT class based on `(vendor, protocol)` combinations defined in `devices_dut.py`, enabling seamless expansion to additional vendors.
- **Target Selection & Parametrized Execution (`conftest.py`):** Resolves the default target from `DUT_TARGET` (`all` by default), exposes `--dut-target` (`all`, `netconf`, `restconf_json`, `restconf_xml`), and dynamically parametrizes the module-scoped `dut` fixture via `pytest_generate_tests`, injecting DUT instances (`dut_n`, `dut_r_json`, `dut_r_xml`) into test functions to guarantee behavioral parity across protocols and payload formats.

---

## ⚙️ Installation and Setup

### Prerequisites

- Python installed.
- Git installed.
- Docker and Docker Compose installed.

### Clone the repository

```bash
git clone https://github.com/glberton/netconf_restconf_automation_framework.git
```

### Create and activate a virtual environment

For Windows using Git Bash:

```bash
python -m venv .venv
source .venv/Scripts/activate
```

For Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Start the simulated DUT (`notconf`)

```bash
docker compose up -d
```

This starts the `my-notconf` container exposing:
- **NETCONF** on port `830`
- **RESTCONF** on port `8080` (mapped to container port `80`)
- Local `./my-yang-modules` mounted to `/yang-modules` inside the container.

### Windows Host Note (`watch.sh`)

When running Docker Desktop on Windows, bind mounts (`9P`/`DrvFs`) do not reliably propagate filesystem events to `inotifywait` inside Linux containers. Without event notifications, `notconf` may serve stale datastore values during consecutive NETCONF/RESTCONF reads.

If running on Windows, override or trigger `watch.sh` inside the container environment as needed so file updates in `/yang-modules` are properly detected.

Confirm that the watcher has already been initialized when the container started up (via run.sh).   
`ps -ef | grep -E '[w]atch.sh|[l]oad-oper-data.py'`

Kill the watch.sh and Python (load-oper-data.py) processes.  
`kill -9 $(pgrep -f 'watch.sh|load-oper-data.py')`

Confirm that none of them are running.  
`ps -ef | grep -E '[w]atch.sh|[l]oad-oper-data.py'`

Start the new watcher.  
`nohup /watch.sh /yang-modules/operational python3 /load-oper-data.py --path /yang-modules/operational --sync-file /tmp/sync >/log/watch-operational.log 2>&1 &`

---

## 💻 Test Execution

Use the `--dut-target` CLI option or the `DUT_TARGET` environment variable to select a single protocol/payload target or run across all targets (`all` by default; `DUT_TARGET` is trimmed and lowercased in `conftest.py`, and `--dut-target` overrides it when passed explicitly). When `dut` is requested as a fixture, `pytest_generate_tests` dynamically parametrizes the target keys (`netconf`, `restconf_json`, `restconf_xml`) and maps them to `dut_n`, `dut_r_json`, and `dut_r_xml`.

### Run against all DUT targets (default)

```bash
pytest
```

```bash
pytest --dut-target=all
```

### Run against a single DUT target via `--dut-target`

```bash
pytest --dut-target=netconf
```

```bash
pytest --dut-target=restconf_json
```

```bash
pytest --dut-target=restconf_xml
```

### Run against a single DUT target via `DUT_TARGET`

```bash
DUT_TARGET="netconf" pytest
```

```bash
export DUT_TARGET="restconf_json"
pytest
```

### Run using registered markers

```bash
pytest -m "netconf"
```

```bash
pytest -m "restconf_json"
```

```bash
pytest -m "restconf_xml"
```

```bash
pytest -m "vendor1"
```

### Run a specific test file or test case (with `--dut-target` or `DUT_TARGET`)

```bash
pytest tests/vendor1/test_security_door.py --dut-target=restconf_json
```

```bash
DUT_TARGET="netconf" pytest -k "test_security_door_lifecycle"
```

---

## 🌎 Environment Variables

Test execution and device connection parameters in `conftest.py` and `src/devices_dut.py` support environment variables with sensible local defaults for `notconf`.

| Variable | Description | Default |
|---|---|---|
| `DUT_TARGET` | Default DUT target selection (`all`, `netconf`, `restconf_json`, `restconf_xml`) when `--dut-target` is omitted | `all` |
| `DUT_IP` | IP address or hostname of the target DUT | `127.0.0.1` |
| `DUT_NETCONF_PORT` | NETCONF SSH port | `830` |
| `DUT_RESTCONF_PORT` | RESTCONF HTTP port | `8080` |
| `DUT_USER` | Authentication username | `admin` |
| `DUT_PASSWORD` | Authentication password | `admin` |

### Configure environment variables (Unix-like shell syntax)

```bash
export DUT_TARGET="all"
export DUT_IP="127.0.0.1"
export DUT_NETCONF_PORT="830"
export DUT_RESTCONF_PORT="8080"
export DUT_USER="admin"
export DUT_PASSWORD="admin"
```

Execute the tests:

```bash
pytest
```

Environment variables can also be defined inline:

```bash
DUT_TARGET="netconf" \
DUT_IP="127.0.0.1" \
DUT_USER="admin" \
DUT_PASSWORD="admin" \
pytest
```

### Security Note

For non-local or staging environments, always inject credentials via environment variables or CI/CD secrets rather than hardcoding sensitive values in source files.

---

## 📊 Test Reports

The project uses **pytest-html** to generate self-contained HTML test execution reports.

Reports are automatically created in the `reports/` directory via the `pytest_configure` hook in `conftest.py`, including an execution timestamp in the filename.

Example:

```text
reports/
├── tests_report_2026-11-25_18-30-00.html
└── tests_report_2026-11-25_18-45-12.html
```

### Report contents

The generated HTML reports include:

- Execution summary with total duration and environment metadata.
- Passed, failed, and skipped test results broken down by target/protocol (`netconf`, `restconf_json`, `restconf_xml`).
- Detailed step-by-step logs formatted with timestamps, module names, and XML/JSON payloads.

To review the results, open the generated `.html` file in any web browser.

---

## 🧪 Test Scenarios

Each test scenario below is executed against the selected protocol/payload target(s) (`netconf`, `restconf_json`, and `restconf_xml` when `--dut-target=all` or `DUT_TARGET=all`) based on the `smart-office.yang` data model.

| Test Scenario | Description |
|---|---|
| `test_system_enabled` | Retrieves and toggles the `system-enabled` boolean configuration leaf in the running datastore |
| `test_read_all_security_doors` | Queries all configured `security-door` entries and validates required YANG schema fields |
| `test_security_door_lifecycle` | Validates full CRUD lifecycle: verifies non-existence, creates a door (`POST`/`PATCH`/`edit-config`), verifies creation, deletes the door, and confirms removal |
| `test_security_door_invalid_clearance` | Ensures invalid `allowed-clearance-level` values are rejected with `ValueError` prior to device configuration |
| `test_system_status` | Queries operational datastore telemetry (`active-connections` and `last-badge-scanned`) and verifies normalized data types |
