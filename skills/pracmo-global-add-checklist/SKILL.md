---
name: pracmo-global-add-checklist
display_name: Pracmo Add Checklist
description: "Add a runnable Checklist to an existing Pracmo Track, including pre-departure, pre-appointment and pre-delivery key-item checklists, with text and image blocks per item. Use when the user asks to create a checklist, a pre-flight or pre-visit check, something they must not forget, or an item-by-item confirmation list. Must read and select an existing Track owned by the API Key account; never create a Track. Checklist images must be grounded in reliable sources, reviewed for item consistency, uploaded inside the account and finalized as HTTPS URLs."
description_en: "Add a runnable Checklist to an existing Pracmo Track: checkable key items, groups and required items, with grounded image review and upload."
category: productivity
version: 0.1.0
author: Pracmo (evertrain)
user-invocable: true
---

# Pracmo Add Checklist

Create a Checklist inside a Track the user already owns. Content belongs to the user afterwards and can be advanced to public sharing later; this skill never creates a Track and contains no public checklist submission or review operations.

Read `references/checklist-json-contract.md` completely before starting. When images, factual item positions, document appearance, procedural descriptions or safety content are involved, also read `references/checklist-image-grounding-and-review.md` completely.

## Mandatory Prerequisite: Read and Select a Track

Call `GET /open/v1/learning-tracks?state=active&pageSize=100` (via `pracmocli --env global tracks list`); install `pracmocli` with `npm install -g @pracmo/pracmo-cli` (no Python/Pillow/oss2 dependencies). Confirm the session first with `pracmocli --env global auth status`, or provide a Key through the `PRACMO_API_KEY` environment variable. When not signed in, ask the user to run `pracmocli --env global auth login --agent <agent-id>` (or get a Key at `https://www.pracmo.app/app/api-key`); never let the user paste a Key into the chat.

```bash
pracmocli --env global tracks list "track keyword"
```

Use a single unambiguous match and state the Track name before creating anything. 🔴 STOP: when several Tracks plausibly match, list their titles and `trackId` values and let the user choose — never guess, and do not continue before the user confirms. When there is no active Track, stop and reply verbatim:

```text
No existing Track is available. Please create a Track in the Pracmo mobile app first, then tell me and I can read it and add a Checklist.
```

Never create a Track. If the user asks for a new Track, only point them to the mobile app.

## Designing a Checklist

This skill only creates **checklist content** (`is_template` is pinned to false and immutable after creation) — a checklist that can be run immediately, run repeatedly, and keeps its own history. Checklist templates are out of scope here.

- A checklist is a **confirmation list of key items**, not a to-do list, not a schedule or reminder, and not a full breakdown of one task. The work itself belongs to the user; the checklist only guards what is easy to forget.
- Each item is **one checkable yes/no statement**: after doing it the user can answer yes or no, for example "Documents are in the carry-on bag". If you cannot phrase an item as a checkable statement, leave it out.
- Keep items **few and critical**: typically 5–12, at most 30. The longer the list the less anyone reads; prefer omitting an item over adding something the user can judge on the spot.
- Keep only items where **missing them has a real cost**. Items with no cost are checklist fatigue — delete them.
- An item title is at most 255 characters, and titles must be unique within one checklist (the server rejects duplicate titles).
- **Be restrained with required items**: `isRequired=true` means a conclusion must be given this time. Too many required items means no emphasis at all — usually no more than half of all items.
- One checklist serves **one clear occasion**: use `scene` for the situation, `whenToUse` for the pause point where checking should start, and `description` for what omissions this checklist prevents. Together they tell the user when to open it.
- Use `groupTitle` only when segmentation is genuinely needed (for example "Before leaving / After arriving at the airport"); flat is the default.
- Do not generate account, track ownership, source, template flag, share, publication, review, run or check-in data.

Minimal complete request (no images):

```json
{
  "schemaVersion": "pracmo-track-checklist@v1",
  "clientRequestId": "checklist-20260925-flight-prep",
  "checklist": {
    "title": "First flight with my parents",
    "scene": "Before departure",
    "whenToUse": "The night before leaving and before heading to the airport",
    "description": "Prevents key omissions around documents, baggage and check-in",
    "items": [
      {
        "title": "Documents and boarding pass are in the carry-on bag",
        "isRequired": true,
        "blocks": [{ "blockType": "text", "payload": { "text": "Not in the checked baggage" } }]
      },
      { "title": "Power bank is in the carry-on baggage" },
      { "title": "Check-in counter and boarding gate confirmed" }
    ]
  }
}
```

## Output and Grounding (Hard Requirements)

This section ranks with design and image gates: if any condition fails, do not deliver and do not create.

- **Every item must be checkable on the spot**: the user can clearly say "confirmed" or "not done yet". Anything that only asks the user to "pay attention" or "think about it" must be rewritten as a checkable statement or removed.
- **No action instructions**: a checklist does not direct the user's process ("log in, then print" is a step, not a confirmation). Keep outcome states, not procedures.
- **Put criteria in blocks**: when a statement needs a definition of "what counts as done", write the criterion in that item's `text` block (for example "Rated energy no more than 100Wh"), not inside the title.
- **Factual content must be grounded**: numbers, limits, deadlines, institutional rules, document requirements and professional relationships must come from user material or from **sources actually opened**. Prefer official rules, formal standards and first-party carrier or issuer documentation; never rely on parametric memory. Search snippets only locate sources and cannot be the sole evidence. When something cannot be confirmed, remove the claim, soften it into a non-factual statement, or ask the user for material.
- **Worth repeating**: a checklist should be re-runnable with room to vary, not a one-off task; do not write prices, promotions or temporary policies that expire quickly. When time-sensitive content is truly required, use a first-party page actually opened and state the date it was checked.
- **No overlapping scenarios**: do not put two mutually implied or contradictory items in one checklist (for example "Passport is in the bag" and "All documents are packed"). Server health checks flag these as duplicates or contradictions.
- **Concrete safety boundaries**: health, medication and travel-safety content gives general confirmation items and reminders only, never individual advice, and never promises outcomes. For medical, medication or legal judgement, the checklist only asks whether a professional was consulted; it does not replace professional conclusions.

## Image Authoring Package

Use images only when they explain **item position, document appearance, identifying features or step comparison**. Never add purely decorative images.

Images may only be web-downloaded originals or real scene generation. For generated images the entire finished image must be produced directly by the image generation tool; local layout is forbidden by default: do not use Pillow, Canvas, SVG, HTML/CSS, screenshot collage, post-hoc text overlay, perspective compositing or code drawing to place items, text, numbers, arrows or backgrounds onto the image. Only compression, format conversion, metadata cleanup and transparency handling that do not change visible content are allowed. When there is a wrong character, wrong number, wrong item, misleading position or anything untrue, regenerate the whole image; exceptions are allowed only when the user explicitly requests local layout or compositing, and must be recorded.

When image generation keeps failing or makes no progress, stop retrying (never more than 3 attempts for the same image), report progress to the user, and offer options: switch source mode, adjust the scene description, or retry later.

Author with two files:

- `checklist.authoring.json`: keeps the final API structure, with each image block `payload.url` temporarily set to `asset://<assetId>`.
- `checklist-images.json`: uses `pracmo-checklist-images@v1` and records sources, facts, exact text/numbers, item relations, block positions, license and review.

```json
{
  "blockType": "image",
  "payload": {
    "url": "asset://baggage-tag",
    "caption": "The baggage tag belongs on the handle"
  }
}
```

Compress into a separate review directory first:

```bash
pracmocli --env global images compress \
  --manifest output/<slug>/checklist-images.json \
  -o output/<slug>/reviewed/checklist-images.json \
  output/<slug>/checklist.authoring.json
```

Compression clears the previous `review`. You must open the actual files in `reviewed/assets/` and inspect them again, then write the real SHA-256 into `review.reviewedSha256`.

## Image and Consistency Hard Gate

Compare each image against its source, caption, checklist item title and criterion block:

1. Verify every character, label, symbol, number, unit, limit and deadline in the image.
2. Verify item position, orientation, connector direction, colour features and ordering; mirroring or reversal must not mislead.
3. The image must match its caption, checkable statement and criterion; never illustrate a conclusion that is not a checklist item.
4. Verify safety notes, contraindications and risk statements; never present something requiring professional confirmation as self-judgeable.
5. Check whether cropping, highlighting or arrows mislead, and whether it stays legible when scaled down on a phone.
6. Sources and licenses are complete; claims, values and relations in factual images are all traceable.

OCR and vision models can only assist; they never replace item-by-item comparison. Any uncertainty, conflicting source, item ambiguity or safety issue must be corrected and reviewed again first. 🛑 You MUST NOT create anything until every single item passes.

```bash
pracmocli --env global images validate \
  --stage reviewed \
  --type checklist \
  --manifest output/<slug>/reviewed/checklist-images.json \
  output/<slug>/checklist.authoring.json
```

## Image Upload and Finalization

After the reviewed validation passes, run:

```bash
pracmocli --env global images finalize \
  --manifest output/<slug>/reviewed/checklist-images.json \
  --type checklist \
  -o output/<slug>/checklist.json \
  output/<slug>/checklist.authoring.json

pracmocli --env global images validate --stage finalized --type checklist output/<slug>/checklist.json
```

Finalization builds a deterministic key from `clientRequestId + assetId + reviewedSha256`, uploads into the caller's own `practiceAssets` prefix, downloads again to compare hashes, then replaces `asset://` with an HTTPS `payload.url`. The CLI has every capability built in; there are no Python/Pillow/oss2 dependencies, and the finalize command must not be bypassed.

A checklist without image blocks skips compression, review and finalization: write `output/<slug>/checklist.json` directly (without `checklist.authoring.json`) and create it after the same command passes:

```bash
pracmocli --env global images validate --stage finalized --type checklist output/<slug>/checklist.json
```

After a failed or timed-out creation, reuse the same `checklist.json`; do not finalize again, change URLs or change the request ID. `checklist-images.finalized.json` is a resume ledger and must never be sent to the checklist API.

## Creation

🛑 Confirm each point before creating: the target Track comes from the active list read in this session, every applicable gate has passed, and the user has authorized the actual creation — if any fails, stop immediately and do not create.

```bash
pracmocli --env global checklists add <trackId> output/<slug>/checklist.json
```

This calls `POST /open/v1/learning-tracks/:trackId/checklists`. The `trackId` must come from the active Tracks just read with the current API Key. The created object is **runnable checklist content**; the user can start checking it immediately under "Track detail → Checklists" in the Pracmo app. This skill contains no public checklist submission or review operations.

## Idempotency and Feedback

- Retrying the same content keeps the same `clientRequestId` and the identical final JSON; the same ID with different content conflicts.
- 🛑 When the user only asks for a draft, save and show the draft and stop — do not upload and do not call the create endpoint.
- On success report the Track, `trackId`, checklist title, `checklistId`, item count, required item count and image count; content belongs to the user and can be advanced to public sharing later.
- **Fixed reminder after creation**: tell the user the checklist was created in "<Track name>" and can be opened and started under "Track detail → Checklists" in the Pracmo app; a checklist can be run repeatedly and every run keeps its own history.
- Stop when the Track does not exist, has ended, or is not owned by the current user; never silently redirect to another Track.

## Red Lines (Never Do)

- Create a Track, or call any Track creation/import endpoint.
- Create a checklist template, submit publicly, or call share, review or import endpoints.
- Turn to-dos, schedules, reminders or a full task breakdown into a checklist, or write items that cannot be checked on the spot.
- Use parametric memory, search snippets or unopened reprints as factual evidence.
- Apply local layout or compositing to generated images (unless the user explicitly requests it and it is recorded).
- Fake `review` fields to pass validation, or skip the compress → review → validate flow.
- Bypass `images finalize` by assembling URLs by hand; on retry, change the `clientRequestId` or modify the JSON.
- Create anything while a gate is failing or the user has not authorized it.

## Exit Codes and Recovery Actions

Write operations are **not retried automatically**. Before submitting, `--dry-run` performs local structural validation only and sends no request.

| Code | Meaning | Recovery action |
|------|---------|-----------------|
| 0 | Success | Parse the stdout JSON |
| 1 | Argument/usage error | Check `pracmocli help` and fix the command; do not change JSON content |
| 2 | Not signed in / credentials expired | Ask the user to run `pracmocli --env global auth login --agent <agent-id>` (or get a Key at `https://www.pracmo.app/app/api-key`) |
| 3 | Business error (backend 4xx, not a conflict) | Follow the stderr message; for duplicate titles, item limits or Track ownership, fix the content or re-read the list and let the user confirm |
| 4 | Network/timeout | **Retry with the same `clientRequestId` and byte-identical JSON**; never generate a new ID |
| 5 | Conflict (409 idempotency conflict) | Content unchanged → verify the earlier result; content materially changed → generate a new `clientRequestId` |
| 6 | Local gate failed (validation) | Fix the image or checklist items and **validate fully again**; **do not create** |

> The checklist image pipeline **must pass `--type checklist`**. Omitting it validates the checklist JSON
> with the exercise validator, which fails as
> `request top-level keys must be exactly schemaVersion, clientRequestId, exercise`.
> Also confirm that the `stage` and `type` in the validation output match your intent — releasing the wrong
> gate stage has irreversible consequences.

See `references/cli-commands.md` for the command reference.