---
paths:
  - "src/**/api.py"
  - "src/**/routes*.py"
---

# API rules — FastAPI routes

These rules activate for any FastAPI route or API surface file.

## Response models

Every endpoint must declare a Pydantic `response_model`.
Never return raw dicts from route handlers — wrap in a typed model.

## Error responses

Use `fastapi.HTTPException` for client errors (4xx).
Use a global exception handler (registered in `app.py`) for 5xx.

```python
@router.get("/notes/{note_id}", response_model=NoteOut)
async def get_note(note_id: str, store: NoteStore = Depends(get_store)):
    note = store.get(note_id)
    if note is None:
        raise HTTPException(status_code=404, detail=f"Note {note_id!r} not found")
    return note
```

## Dependency injection

Use `Depends()` for every shared resource (store, config, auth).
Never instantiate services inside route handlers.

## Versioning

All routes are prefixed `/api/v1/`.
When adding a breaking change introduce `/api/v2/` rather than mutating v1.

## OpenAPI docs

Add `summary=` and `description=` to every `@router` decorator.
Tag routes by resource: `tags=["notes"]`, `tags=["tags"]`, etc.
