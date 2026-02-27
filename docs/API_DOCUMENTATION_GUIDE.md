# API Documentation Guide

This guide explains how to document APIs in this project in a way that is helpful for both developers and business stakeholders.

## Recommended Documentation Strategy

Use a two-layer model:

1. OpenAPI-first technical contract
- FastAPI already generates OpenAPI from code.
- Keep request/response models in `pydantic` schemas.
- Add endpoint summaries, descriptions, and response examples in route decorators.
- Treat `/docs` and `/openapi.json` as the contract source of truth.

2. Human-friendly operational docs
- Explain business purpose, workflows, error handling, retries, and ownership.
- Include realistic examples and "what to do when it fails" guidance.
- Keep this in markdown in `docs/`.

## What Good API Docs Should Include

For each endpoint, capture:
- Purpose: Why this endpoint exists.
- Inputs: Required/optional fields, validations, defaults.
- Outputs: Success shape and key fields.
- Errors: Common status codes and how to resolve.
- Idempotency behavior: Safe retry guidance.
- Latency expectations: Synchronous vs async behavior.

For each service, capture:
- Base URL and environment-specific hostnames.
- Dependencies (Redis, Postgres, other services).
- Health endpoints and SLO expectations.
- Authentication and authorization model.

## Suggested Structure for This Repo

- `docs/API_REFERENCE.md`: endpoint catalog and examples.
- `docs/API_CHANGELOG.md`: backward-incompatible changes, deprecations.
- `docs/API_STANDARDS.md`: naming, versioning, status codes, pagination, errors.

## Writing Style Rules

- Prefer plain language over internal jargon.
- Put business intent before technical detail.
- Use concrete examples (`curl` + JSON).
- Document failure scenarios explicitly.
- Keep examples copy-paste ready.

## Versioning and Lifecycle

- Use explicit versioned routes (already using `/api/v1`).
- Add deprecation windows before breaking changes.
- Mark deprecated endpoints in docs with removal target date.

## Error Contract Recommendation

Standardize error response shape across services:

```json
{
  "error": {
    "code": "UPSTREAM_UNAVAILABLE",
    "message": "etl-service unavailable",
    "details": "timeout"
  }
}
```

## Documentation Workflow

1. Implement or modify endpoint.
2. Update schema models and route metadata.
3. Regenerate/verify OpenAPI (`/openapi.json`).
4. Update `docs/API_REFERENCE.md` examples.
5. Add tests for success + expected failures.

## Immediate Next Improvements

- Add explicit `summary`, `description`, and `responses` to all FastAPI routes.
- Add standardized error envelope middleware.
- Add auth section once RBAC is enabled.
