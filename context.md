# Adaptive Second Brain — Context
**Last updated:** 2026-04-22
**Status:** active

## Current State

Core backend is built and functional:
- Auth: JWT-based email/password auth (`api/routes/auth.py`, `core/services/auth_services.py`)
- Documents: R2 upload + DB metadata write fully implemented (`api/routes/documents.py`, `core/services/document_services.py`, `database/db_access/document_access.py`)
- RAG: Pluggable via factory pattern — `dev_rag.py`, `placeholder_rag.py`, `production_rag.py` under `core/RAG/implementations/`; selected via `core/RAG/rag_factory.py`
- Chat: Chat sessions + messages with RAG-powered responses (`api/routes/chat.py`, `core/services/chat_services.py`, `database/db_access/chat_access.py`)
- Query logging: `database/db_access/query_log_access.py`
- Frontend: Basic HTML/JS (`frontend/index.html`, `login.html`, `chats.js`, `chat-card.js`)

## Upload Pipeline — Implemented

All layers wired and verified:
- `config/r2_client.py` — singleton boto3 client
- `core/entities/document_entity.py` — `DocumentUpload` (route→service, has `file_bytes`), `DocumentCreate` (service→db, has `r2_key`), `DocumentRetrieve`; `ProcessingStatus` enum defined here and imported by `database/models.py`
- `core/services/document_services.py` — `upload_document(doc: DocumentUpload, db)`: R2 put_object → build `DocumentCreate` → call db_access; returns dict with `document_id`, `r2_key`, `user_id`, metadata
- `database/db_access/document_access.py` — `save_document_metadata(doc: DocumentCreate, db) -> DocumentRetrieve`
- `api/routes/documents.py` — content-type check, 10MB cap, build `DocumentUpload`, call service, return `DocumentCreate` schema
- `database/models.py` — `Document` model with `file_name`, `r2_key`, `created_at` columns

## In Progress

Doc processing pipeline — partially implemented. `extract_text_from_document` and `chunk_text` are done. `embed_chunks` and `add_to_db` are next. DB model + user key storage still needed before those can be completed.

## Doc Processing Pipeline — Next Feature

Decisions locked (see `docs/decisions.md`):
- Embeddings: `text-embedding-3-small` via OpenAI API, user-provided key stored per-user in DB
- LLM: user-provided OpenAI API key stored per-user in DB (same key covers embeddings + LLM)
- Processing trigger: FastAPI `BackgroundTask` on upload

Planned pipeline: R2 (raw PDF) → pdfplumber (text) → fixed-size chunking → OpenAI `text-embedding-3-small` (embed, using user's stored OpenAI key) → pgvector (store) → update `processing_status=COMPLETED`

ClickUp tasks created, tagged `doc processing` in Projects list. First 3 in Daily To-Do as in progress.

## Open Tasks

- [x] Introduce Claude to second brain project
- [x] Get R2 API credentials + set up .env
- [x] Build /upload endpoint (FastAPI + multipart)
- [x] Configure boto3 + push files to R2
- [x] Extract file metadata + write to DB
- [x] End-to-end test: upload → R2 → DB
- [x] PR #10 merge `docuemnt_db_offloading` into main
- [x] Install pdfplumber + openai SDK, verify embed call works — [86b9fddeh](https://app.clickup.com/t/86b9fddeh)
- [x] Build text extraction service (fetch PDF from R2, parse to raw text) — [86b9fddf4](https://app.clickup.com/t/86b9fddf4)
- [x] Build chunking logic (RecursiveCharacterTextSplitter, size=1000, overlap=200) — [86b9fddfa](https://app.clickup.com/t/86b9fddfa)
- [ ] Build embedding logic (OpenAI text-embedding-3-small) — [86b9fddfh](https://app.clickup.com/t/86b9fddfh)
- [ ] Add DocumentChunk DB model + pgvector migration — [86b9fddfp](https://app.clickup.com/t/86b9fddfp)
- [ ] Wire background task in upload route — [86b9fddfu](https://app.clickup.com/t/86b9fddfu)
- [ ] Add user OpenAI API key storage (field + update endpoint) — [86b9fddg8](https://app.clickup.com/t/86b9fddg8)
- [ ] Update production RAG to query pgvector — [86b9fddge](https://app.clickup.com/t/86b9fddge)

## Next Session — Start Here

Remaining build order:
1. `DocumentChunk` DB model + pgvector migration — needed before `add_to_db` can write — [86b9fddfp](https://app.clickup.com/t/86b9fddfp)
2. User OpenAI key storage: add `openai_api_key` field to User model + update endpoint — needed before `embed_chunks` — [86b9fddg8](https://app.clickup.com/t/86b9fddg8)
3. Implement `embed_chunks(chunks, api_key)` in `processing_services.py` — `from openai import OpenAI; client.embeddings.create(model="text-embedding-3-small", input=chunks)` — [86b9fddfh](https://app.clickup.com/t/86b9fddfh)
4. Wire `add_to_db` + `vectorize_document` fully — [86b9fddfu](https://app.clickup.com/t/86b9fddfu)
5. Update production RAG to query pgvector — [86b9fddge](https://app.clickup.com/t/86b9fddge)

Current `processing_services.py` state:
- `vectorize_document(doc_data, user_id, db)` — orchestrator, wired as BackgroundTask from route; calls extract + chunk (stubs for embed + add_to_db)
- `extract_text_from_document(r2_key)` — fetches PDF from R2, parses with pdfplumber, returns str
- `chunk_text(text)` — RecursiveCharacterTextSplitter, chunk_size=1000, overlap=200, returns List[str]

Note: `vectorize_document` missing `None` guard after `extract_text_from_document` call — add before next session.

## Recent Changes

- **PR #9 (rn_rag)** — introduced RAG factory pattern; three pluggable implementations (dev, placeholder, production)
- **PR #8 (chat_message_features)** — completed chat + message endpoints
- **Session 2026-04-16 (1)** — Designed full upload pipeline architecture; decisions logged
- **Session 2026-04-16 (2)** — Implemented and debugged full upload pipeline; all layers verified clean
- **Session 2026-04-16 (3)** — E2E test passed (fixed missing .com in R2 endpoint URL); PR #10 opened; doc processing pipeline designed and tasked out; decisions locked in decisions.md
- **Session 2026-04-20** — Switched embedding strategy to OpenAI `text-embedding-3-small` (user-provided key); finalized full pipeline data flow and build order; `processing_services.py` scaffolded; `upload_document` updated to return `document_id` + `r2_key`
- **Session 2026-04-22** — Wired BackgroundTask in `documents.py` (`vectorize_document` as orchestrator); implemented `extract_text_from_document` (R2 fetch + pdfplumber) and `chunk_text` (RecursiveCharacterTextSplitter); route mismatch fixed
