<div align="center">

<img src="assets/hero.svg" alt="Capy Desktop Bridge" width="100%" />

[![Release v0.1.0](https://img.shields.io/badge/release-v0.1.0_experimental-bf5929?style=flat-square)](https://github.com/Uderwood-TZ/capy-desktop-bridge/releases/tag/v0.1.0) [![Windows](https://img.shields.io/badge/Windows-local-1672AE?style=flat-square)](#quick-start) [![MCP](https://img.shields.io/badge/MCP-stdio-46556C?style=flat-square)](https://modelcontextprotocol.io/) [![MIT license](https://img.shields.io/badge/license-MIT-4C596A?style=flat-square)](LICENSE)

[Quick start](#quick-start) &nbsp;·&nbsp; [Tools](#tools) &nbsp;·&nbsp; [Model policy](#fixed-model-policy) &nbsp;·&nbsp; [Changelog](CHANGELOG.md) &nbsp;·&nbsp; [中文](#中文简介)

</div>

**`@Capy`** checks which DeepSeek model Capy Desktop will actually run. The bridge requires the ad-supported **V4.1 Flash 1214** entry, **Max** reasoning and **Ultrafast** speed before it submits a prompt.

> `@Capy` Check whether the free DeepSeek route is available on this account. Report the selected model, reasoning and speed.

Start with `status`. If Capy rejects the free route, the bridge returns the reason before sending your question.

> [!IMPORTANT]
> **Experimental.** The tested account received a regional denial. Four Codex clients verified the rejection path. A successful response on an eligible free route still needs verification.

**Related projects** &nbsp;·&nbsp; [Example and setup](https://uderwood-tz.github.io/codex-bridges/projects/capy-desktop/) &nbsp;·&nbsp; [All 11 plugins](https://uderwood-tz.github.io/codex-bridges/#marketplace)

Try [DeepSeek](https://github.com/Uderwood-TZ/deepseek-web-bridge) for browser research or [OpenAI Personal](https://github.com/Uderwood-TZ/openai-personal-bridge) for per-request model and reasoning choices with your own API key.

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
python register.py --output-root (Join-Path $env:LOCALAPPDATA "Capy-Bridge")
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

## 中文简介

用 [DeepSeek](https://github.com/Uderwood-TZ/deepseek-web-bridge) 做网页检索，或通过 [OpenAI Personal](https://github.com/Uderwood-TZ/openai-personal-bridge) 使用自己的 API 密钥，逐次选择模型与推理强度。 [查看示例](https://uderwood-tz.github.io/codex-bridges/projects/capy-desktop/#zh) · [中文插件目录](https://uderwood-tz.github.io/codex-bridges/zh/#marketplace)

先用 `@Capy` 调用 `status` 核对免费模型是否可用。当前测试覆盖了客户端拒绝该线路时的处理流程，尚未验证符合条件的账号能否拿到完整回答。

---

[Back to quick start](#quick-start) &nbsp;·&nbsp; [Release notes](https://github.com/Uderwood-TZ/capy-desktop-bridge/releases) &nbsp;·&nbsp; [Report an issue](https://github.com/Uderwood-TZ/capy-desktop-bridge/issues/new)
