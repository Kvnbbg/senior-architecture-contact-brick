# Anti-Vibe Coding – Isolated Senior Brick

A rigorously architected, fully typed, unit-tested contact processing brick.

## Why this exists

This repository demonstrates the opposite of disposable "vibe-coded" output:
- Strict typing at every boundary (Pydantic ConfigDict strict + frozen)
- Clean architecture layers (domain / application / api)
- Zero framework leakage into domain logic
- 100 % unit test coverage of the business rules
- Explicit invariants and security-minded sanitization

## Structure

```
src/
  domain/models.py          # Sealed domain entities
  application/service.py    # Pure business logic
  api/schemas.py            # External contracts
  api/router.py             # FastAPI adapter
tests/
  test_contact_brick.py     # Comprehensive unit + API tests
```

## Running the tests

```bash
cd src && PYTHONPATH=. pytest ../tests -v
```

All tests must pass before any commit.

## Design decisions

- Domain models are frozen and strict – no accidental mutation or coercion.
- Application service is pure and framework-agnostic.
- API schemas are separate DTOs to avoid exposing internal IDs or timestamps prematurely.
- Risk scoring and SLA estimation are explicit and testable.
- HTML stripping and sensitive-data detection as defensive measures.
