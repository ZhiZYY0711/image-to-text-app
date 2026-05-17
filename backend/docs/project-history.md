# Project History

## Current State

- Backend-only FastAPI service for image-to-text analysis.
- Entry point is `main.py`; dependencies are declared in `requirements.txt`.
- No business-line histories exist yet.

## Active Constraints

- Keep the backend simple and explicit.
- Do not record secrets or local API keys in history.
- Use focused verification for startup/import regressions.

## Recent Milestones

- 2026-05-13: Initialized project history for backend startup debugging.
- 2026-05-13: Fixed backend startup failure caused by `anthropic==0.18.0` using the removed `httpx.Client(proxies=...)` argument with `httpx==0.28.1`; pinned `httpx<0.28` and added a startup import regression test.
- 2026-05-13: Corrected MiniMax China Token Plan base URL to `https://api.minimaxi.com/anthropic`, renamed model configuration to `MINIMAX_MODEL`, and documented that the MiniMax Anthropic-compatible API does not support image input.
- 2026-05-13: Switched image analysis provider from MiniMax Anthropic-compatible text API to DashScope Qwen vision through the OpenAI-compatible `/chat/completions` endpoint.
- 2026-05-13: Added Qwen streaming analysis endpoint, Chinese-only prompt guidance, and frontend Markdown rendering for streamed results.

## Verification Log

- 2026-05-13: `.venv/bin/python -m unittest discover -s tests` passed.
- 2026-05-13: Uvicorn started on `127.0.0.1:8765` and `GET /api/health` returned HTTP 200 with `{"status":"ok","api_key_configured":true}`.
- 2026-05-13: `.venv/bin/python main.py` started on default port `8000` and `GET /api/health` returned HTTP 200.
- 2026-05-13: MiniMax China Token Plan text request using `MiniMax-M2.7` returned `ok`; `/api/analyze` returns a structured image-input limitation error instead of surfacing upstream 404/empty text.
- 2026-05-13: `.venv/bin/python -m unittest discover -s tests` passed after Qwen provider switch; `/api/health` reported provider `qwen`; `/api/analyze` succeeded against `qwen3-vl-plus` with a 16x16 PNG data URI.
- 2026-05-13: `.venv/bin/python -m unittest discover -s tests` passed after streaming/UI updates; `/api/analyze/stream` returned Chinese text for a 16x16 PNG.

## Routing Notes

- Backend API startup, dependency, and request handling work belongs to the shared API/service capability.
