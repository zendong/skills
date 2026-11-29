# Track Checklist JSON Contract

The top level allows exactly `schemaVersion`, `clientRequestId` and `checklist`. The version is fixed at `pracmo-track-checklist@v1`.

`clientRequestId` is 8–64 characters using only letters, digits, dots, underscores and hyphens, starting with a letter or digit. Keep it identical when retrying the same content.

Required: `checklist.title`. Optional: `checklist.scene`, `checklist.whenToUse`, `checklist.description`. `title` is at most 200 characters, `scene` at most 500, `whenToUse` at most 1000, `description` at most 2000.

`checklist.items` contains 1–30 checklist items. Each item requires `title` (at most 255 characters, unique within one checklist); optional fields are `isRequired`, `groupTitle`, `groupOrder`, `sortOrder` and `blocks`. When `sortOrder` is omitted the server fills it from the input order in steps of 1000.

Each item holds at most 8 blocks and `blockType` allows exactly three values:

| blockType | Required payload | Notes |
|-----------|------------------|-------|
| `text` | `text` (at most 2000 characters) | Criterion or definition of done |
| `image` | `url` | `asset://<assetId>` while authoring; the final request must be an absolute HTTPS URL with a host; optional `caption` (at most 200 characters) |
| `link` | `url` | Must be an absolute HTTPS URL with a host; optional `title` (at most 200 characters) |

An `image` payload **must not** carry `privateObjectId`: the Open API cannot create a private object binding, so images always use a finalized HTTPS URL.

Image sources and review data live in a separate `pracmo-checklist-images@v1` manifest and are never sent to the server. The final checklist JSON forbids `assetId`, the manifest, `asset://`, `file://`, data URLs and local paths.

Never carry accountId, trackId, `isTemplate`, `sourceType`, `sourceRefId`, share/publication/review state, run records or check-in data. The server binds owner and active Track from the URL and API Key, pins the source to `manual`, and pins the result to runnable checklist content (`is_template=0`).