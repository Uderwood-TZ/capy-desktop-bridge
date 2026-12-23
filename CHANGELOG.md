# Changelog

## 0.1.0 (experimental)

- Added a portable Windows Codex marketplace and a local MCP bridge for the official Capy desktop app.
- Locked the only accepted model to DeepSeek V4.1 Flash 1214 Free with ads, Max reasoning and Ultrafast speed; removed model and billing overrides from the tool schema.
- Checks the actual free model row and official eligibility response before inserting a user's prompt. Rejects unconfirmed model settings and alternate effective models without returning their answers.
- Operates on a dedicated non-input Windows desktop. The app's existing network configuration and ordinary account session remain in place.
- Added a persistent queue, a shared UI lock, isolated per-job folders and a durable send intent for uncertain submissions.
- Added explicit `FREE_REGION_UNAVAILABLE`, `ROUTE_UNVERIFIED` and `EFFECTIVE_MODEL_UNVERIFIED` errors.
- Live verification confirmed that the official Capy client rejected the free route, yielding a terminal job with no attempted prompt transmission and no answer file. Successful inference on an eligible route remains unverified, so this is an experimental release.
- Passed five regression tests and four concurrent fresh Codex app-server gate tests. All four isolated clients reported the official regional rejection without submitting prompts, returning fallback answers or choosing a paid model.
