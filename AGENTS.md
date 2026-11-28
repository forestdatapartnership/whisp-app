# AGENTS.md

Orientation for coding agents working in this repository. Read this before
changing anything.

## What this repository is — and is not

**whisp-app** serves the Whisp web application: the user interface, the HTTP
API, the job workers, and the database and deployment behind them.

Two things Whisp users routinely ask about live elsewhere, and are not yours to
change from here:

| Concern | Where it actually lives |
|---|---|
| Earth Engine datasets, risk indicators, the analysis itself | `openforis-whisp`, a separate Python library (version pinned in `api/pyproject.toml`) |
| The map viewer at whisp.earthmap.org | A separate Earth Map application |

This repository owns the *button* that opens the map viewer, not the viewer.
It calls the analysis library, it does not implement the analysis.

When a problem traces to either of them, say so and stop. That is a complete
answer, not a failure to fix something.

## Layout

- `app/` — Next.js user interface (TypeScript, npm)
- `api/` — FastAPI service and Celery workers (Python ≥ 3.11, uv)
- `db/` — PostgreSQL migrations, applied by a Node script
- `infra/` — GKE manifests, GCP setup, monitoring
- `tests/` — Playwright end-to-end tests
- `docs/` — project documentation
- `.github/workflows/` — CI, deployment, and forum automation

The three deployed images are `app`, `api`, and `db-migrate`.

## Verifying a change

Run these only when asked. Never run them on your own initiative.

```
cd app && npx tsc --noEmit     # type check
cd app && npm run lint         # eslint
cd app && npm run build        # production build
npx playwright test            # end-to-end; needs a reachable database
```

The GeoID client has manual unit tests in `api/tests/`; see the README for the
command. They use simulated HTTP responses and are not currently run by CI.
Report any API behavior that was not validated against a real service.

## Constraints

- Do only what was asked, nothing more: no unrequested checks, builds, tests,
  refactors, or fixes. If something else looks worth doing, mention it and stop.
- Do not edit `.github/workflows/` unless that is the task you were given.
- Do not touch `infra/`, credentials, or anything holding a secret.
  `api/credentials.json` is a local service-account file: never read it, print
  it, or commit it.
- Do not change public API shapes, the database schema, or authentication as a
  side effect of some other fix. Each of those is its own decision, and needs
  to be raised rather than slipped in.
- Prefer the smallest change that resolves the issue. If the fix you believe
  in is large, describe it and stop rather than applying it uninvited.

## Conventions

- Comments record *why*, not *what*. A comment that restates the line beneath
  it should be deleted; one that captures a constraint, a gotcha, or the
  reason behind a non-obvious choice should stay. When an explanation belongs
  in a user-visible field — a CLI description, a workflow input description —
  put it there instead of duplicating it in a comment above.
- Match the idiom, naming, and comment density of the surrounding code rather
  than importing conventions from elsewhere.
- Report outcomes honestly. If a check fails, say so and show the output; if
  you skipped a step, say which.
