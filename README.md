<div align="center">

# Capy Desktop Bridge

### A strict DeepSeek model gate for local Codex workflows.

**DeepSeek V4.1 Flash 1214 · Free with ads · Max · Ultrafast**

[![Release](https://img.shields.io/badge/release-v0.1.0_experimental-f59e0b?style=flat-square)](CHANGELOG.md)
[![MCP](https://img.shields.io/badge/MCP-stdio-3466ec?style=flat-square)](https://modelcontextprotocol.io/)
[![Windows](https://img.shields.io/badge/Windows-isolated_desktop-0078D4?style=flat-square)](#quick-start)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org/)
[![License](https://img.shields.io/badge/license-MIT-555?style=flat-square)](LICENSE)

[Quick start](#quick-start) · [Fixed model policy](#fixed-model-policy) · [Tools](#tools) · [Verification](#verification) · [Changelog](CHANGELOG.md)

</div>

---

Capy Desktop Bridge is an experimental MCP plugin for Codex that checks the official local Capy Desktop app and prepares tasks exclusively for the specified ad-supported DeepSeek model. The local control process uses an isolated Windows desktop and Capy's existing account session.

> **Experimental status.** The official client currently rejects the free route in the tested account's region. The bridge has been tested to return that denial before it submits a prompt. Successful end-to-end inference on an eligible free route still needs verification.

## Fixed model policy

| Setting | Required value |
| --- | --- |
| Model | DeepSeek V4.1 Flash 1214 |
| Billing route | Free with ads |
| Reasoning | Max |
| Speed | Ultrafast |
| Execution | Local PC |

Capy can display the requested model name even when its effective model differs. The bridge selects only the exact free model entry, requires confirmation of its selection and model settings, and rejects an unverified or switched effective model. The public tool schema has no model override or paid fallback.

Capy determines eligibility and account availability. Its free DeepSeek offer is subject to geographic and product-channel restrictions. Review the [official free-model details](https://capy.ai/free) before using the bridge.

## Quick start

### Requirements

- Windows with local Codex plugin support and Python 3.10+.
- The official [Capy Desktop](https://docs.capy.ai/desktop) installed and signed in.
- A Capy account eligible for the specified free route in the app.

Close an ordinary Capy window before starting the isolated bridge. The bridge refuses to operate an existing visible app or tray instance.

```powershell
git clone https://github.com/Uderwood-TZ/capy-desktop-bridge.git
cd capy-desktop-bridge
codex plugin marketplace add .
codex plugin add capy@capy-desktop-bridge
```

Open a fresh Codex conversation and select `@Capy`. Call `status` first. If the official model entry is unavailable, the task will stop with the actual reason and no prompt submission.

## Tools

| Tool | Purpose |
| --- | --- |
| `status` | Verify the isolated desktop and account-level free route. |
| `list_models` | Display the single fixed model and its availability. |
| `ask` | Queue a user-authorized task and wait up to 45 seconds. |
| `start_task` | Create a persistent task ID. |
| `get_task` | Poll or return that job's result. |
| `cancel_task` | Cancel a queued or verified active request. |

The queue is shared across independent MCP clients. Each job has its own results directory. An official denial, uncertain submission or alternate effective model is reported as a failure instead of being treated as a successful DeepSeek response.

## Configuration

| Variable | Purpose |
| --- | --- |
| `CAPY_BRIDGE_ROOT` | Queue and result directory, defaulting to `%LOCALAPPDATA%\CapyDesktopBridge`. |
| `CAPY_EXE` | Optional path to the installed Capy executable. |
| `CAPY_BRIDGE_PYTHON` | Optional Python interpreter for the launcher. |

To set a custom results location and direct MCP registration:

```powershell
python register.py --output-root "D:\Capy-Bridge"
```

The bridge does not embed account credentials, modify account billing, change networking settings or modify Capy itself. It inspects the official app's visible controls and uses only its local loopback development interface. This is an independent project with no Capy or OpenAI affiliation.

## Verification

```powershell
python -m unittest discover -s tests
```

See [CHANGELOG.md](CHANGELOG.md) for the exact live and regression verification performed in the initial experimental release.

The initial test run passed five policy and queue regression tests plus four concurrent Codex client rejection tests. A successful free-model response could not be tested on the rejected account.

## License

[MIT](LICENSE).
