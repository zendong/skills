# pracmocli Command Reference

Every business command prints JSON on stdout (`exit 0` on success); errors go to stderr, with the exit codes in the table below.

> **Argument order**: prefer putting flags **before** positional arguments (`pracmocli images validate --stage reviewed <file>`).
> The CLI accepts both orders, but this form is least error-prone and easiest to compare with the examples verbatim.

## Commands

| Command | Purpose | Required |
|---------|---------|----------|
| `pracmocli auth login --agent <agent-id>` | Issues a binding code and prints the authorization URL (trimmed, unquoted, within 10 seconds) | none |
| `pracmocli auth status` | Session check (no side effects, idempotent); output contains `"logged in"` when signed in | none |
| `pracmocli auth logout --agent <agent-id>` | Revokes the binding and clears local credentials (idempotent, returns 0 even when signed out) | none |
| `pracmocli tracks list [keyword]` | Lists active Tracks (`state=active&pageSize=100`) | none |
| `pracmocli collections list <trackId>` | Lists exercise collections | trackId |
| `pracmocli collections create <trackId> <file>` | Creates an exercise collection (JSON: `name`/`clientRequestId`/optional `description`) | trackId + file |
| `pracmocli exercises add <trackId> <file>` | Creates a finished exercise → `POST /open/v1/learning-tracks/:id/exercises` | trackId + file |
| `pracmocli exercises image-replace <trackId> <exerciseId> <questionId> <file>` | Replaces a question image in place (`PATCH …/image-url`) | 3 IDs + file |
| `pracmocli actions add <trackId> <file>` | Creates an Action → `POST /open/v1/learning-tracks/:id/actions` | trackId + file |
| `pracmocli checklists add <trackId> <file>` | Creates checklist content → `POST /open/v1/learning-tracks/:id/checklists` | trackId + file |
| `pracmocli validate exercise\|action\|collection\|checklist\|replace-image <file>` | Pre-submit structural validation (`--manifest`/`--stage` below) | file |
| `pracmocli images compress --manifest <m> [-o out] <authoring.json>` | Compresses images to ≤512 KiB and clears `review` for a fresh pass | manifest + authoring |
| `pracmocli images validate --stage reviewed\|finalized [--manifest <m>] [--type exercise\|action\|checklist] <file>` | Hard gate validation | file (the reviewed stage also needs a manifest) |
| `pracmocli images finalize --manifest <m> -o <out> [--final-manifest <f>] [--type exercise\|action\|checklist] <authoring.json>` | Direct OSS upload + hash read-back + `asset://` replaced with HTTPS | manifest + out + authoring |
| `pracmocli doctor` | Environment self-check (variables/credentials/**connectivity**, read-only) | none |
| `pracmocli version` | Prints the version | none |

**Shared write flag**: `--dry-run` — local JSON structure validation only, sends no request.

**Validation stage semantics** (always confirm the `stage` and `type` in the output match your intent):

| Stage | Purpose | Extra requirement |
|-------|---------|-------------------|
| `reviewed` | After image review, before upload | Needs `--manifest`; images use `asset://` placeholders |
| `finalized` | Final request (`asset://` replaced) | Images must be absolute HTTPS URLs with no remaining `asset://` |

## Exit Codes

> Keep this table in sync with the "Exit Codes and Recovery Actions" section of SKILL.md.

| Code | Meaning | Handling |
|------|---------|----------|
| 0 | Success | Parse the stdout JSON |
| 1 | Argument/usage error | Check `pracmocli help` |
| 2 | Not signed in / credentials expired | Ask the user to run `pracmocli auth login --agent <agent-id>` |
| 3 | Business error (backend 4xx, not a conflict) | Recover using the stderr message |
| 4 | Network/timeout | Retry with the **same `clientRequestId` and identical JSON** |
| 5 | Conflict (409 idempotency conflict) | Content unchanged → verify the result; content changed → use a new ID |
| 6 | Local gate failed (validation) | Fix the image or checklist items and validate again; **do not create** |

## Global Flags

| Flag | Description |
|------|-------------|
| `--base <url>` | Backend Open API base URL (highest priority) |
| `--env <name>` | Preset `prod` / `pre` / `global` / `local` |

Priority: command-line flags > environment variables > preset > built-in default.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `PRACMO_OPEN_API_BASE` | `https://apis.pracmo.app/open/v1` | Backend base URL |
| `PRACMO_ENV` | `global` | Preset: `prod` (China production) / `pre` (China staging) / `global` (international production) / `local` |
| `PRACMO_API_KEY` | empty | API Key (takes priority over the credentials file) |
| `PRACMO_CREDENTIALS_DIR` | `~/.pracmo` | Credentials directory (0600, survives restarts, isolated by Agent and API address) |
| `PRACMO_HTTP_TIMEOUT_SECONDS` | 30 | HTTP timeout |
| `PRACMO_LOG_LEVEL` | `info` | Log level `debug`/`info`/`warn`/`error` |
| `PRACMO_OSS_ENDPOINT` / `PRACMO_OSS_BUCKET` | from backend STS | Integration-test override only (for example a local minio) |

> The built-in default for `PRACMO_ENV` is `global` (international production). Every command in this skill
> passes `--env global` explicitly, so even if another `PRACMO_ENV` is set on the machine, the wrong region
> is never used.

## Typical Response Shape

```json
{ "success": true, "data": { "checklistId": "cl_xxx", "trackId": "track_xxx", "title": "First flight with my parents" }, "code": "SUCCESS", "message": "success" }
```

> Note: the backend also returns HTTP 200 for **business errors**, expressing failure through `success:false`
> plus `code` (an unknown or expired binding code returns `NOT_FOUND`, for example). The CLI classifies
> results by `success` and `code`, so just read the exit code rather than the HTTP status alone.