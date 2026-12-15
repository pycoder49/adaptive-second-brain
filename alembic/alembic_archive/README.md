# Archived migrations

Pre-baseline migration history (Feb–Apr 2026). **Not run by Alembic**: it only scans `alembic/versions/`.

Why archived: these revisions assumed the tables already existed (they were created by
`Base.metadata.create_all()` in `api/main.py`), so `alembic upgrade head` could not rebuild
an empty database. Replaced by a single baseline revision in `alembic/versions/`.

Kept for reference only. Do not move back into `versions/`.
