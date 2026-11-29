# Checklist Image Grounding and Strict Review

This specification applies to image blocks in `checklist.items[].blocks[]`. The value of an image is to explain item position, document appearance, identifying features or step comparison accurately, not to decorate.

## Source Priority

1. Original material provided by the user and actually read.
2. Official rules, formal standards and first-party documentation from the carrier, organiser or issuing authority.
3. Professional organisations, public institutions or manufacturer documentation.
4. Reputable secondary material that links back to first-party evidence.

Search snippets, unattributed reprints, social media content and parametric memory cannot be the sole evidence. Document appearance, limits, deadlines, safety or legal content is high-risk factual material; when sources are insufficient or conflicting, stop and do not invent general conclusions.

## Manifest Contract

The top level uses `pracmo-checklist-images@v1`, with `clientRequestId` matching the checklist and containing `resources` and `assets`. Each resource records a unique `resourceId`, `title`, `publisher`, HTTPS `url`, `sourceType`, `retrievedAt` and either `version` or `publishedAt`. `sourceType` allows only `primary`, `official`, `standard`, `peer_reviewed` and `reputable_secondary`.

Each asset:

```json
{
  "assetId": "baggage-tag",
  "localPath": "assets/baggage-tag.png",
  "altText": "Baggage tag on the handle",
  "factuality": "factual",
  "provenance": "generated_from_sources",
  "sourceMode": "real_scene_generated",
  "sourceDetails": {
    "generationMethod": "Generated the entire finished image directly with the image generation tool",
    "resourceIds": ["r1"],
    "wholeImageGenerated": true,
    "localLayoutApplied": false
  },
  "license": "original",
  "claims": [{"claimId": "claim-1", "text": "The fact the image fully expresses", "resourceIds": ["r1"]}],
  "expectedVisibleText": [],
  "containsNumbers": false,
  "expectedValues": [],
  "expectedRelations": [{"subject": "Baggage tag", "relation": "attached to", "object": "the handle", "notes": "Must match the checklist item"}],
  "usedBy": [{"itemIndex": 1, "blockIndex": 0}],
  "review": {}
}
```

When an image contains document, limit or deadline numbers, set `containsNumbers` to true and register `label`, exact `displayValue`, optional `unit` and `resourceIds` for every value in `expectedValues`; never sample numbers. Local paths must be relative to the manifest directory; absolute paths, `..` and symlinks pointing outside the directory are forbidden.

## Authoring Boundaries

- `web_downloaded` records the original HTTPS URL, download SHA-256, resource IDs and license; `real_scene_generated` records the generation method, resource IDs, `wholeImageGenerated: true` and `localLayoutApplied: false`.
- Local layout is forbidden by default for generated images: do not use Pillow, Canvas, SVG, HTML/CSS, screenshot collage, post-hoc text overlay, perspective compositing or code drawing to change visible content, and do not recombine a generated base image with items, documents, labels, arrows or backgrounds.
- Only compression, format conversion, metadata cleanup and transparency handling that do not change visible content are allowed. Unless the user explicitly requests local layout or compositing, any wrong character, wrong number, wrong item position, wrong orientation, safety issue or anything untrue requires regenerating the whole image.

## Review

You must open the compressed final file to be uploaded, zoom in and compare item by item: text, labels and numbers; items, components, connector orientation and position; arrows, mirroring and step ordering; consistency with the caption, the checkable item statement and the criterion block; safety notes and contraindications; mobile readability and compression artefacts.

On success, write:

```json
{
  "sourceVerified": true,
  "pixelInspected": true,
  "textVerified": true,
  "numbersVerified": true,
  "itemConsistencyVerified": true,
  "mobileReadabilityVerified": true,
  "misleadingCueChecked": true,
  "reviewedSha256": "64-character lowercase SHA-256 of the compressed file",
  "reviewedAt": "ISO-8601",
  "notes": "Record the concrete item position, relation, safety condition and checklist consistency findings"
}
```

Never fake true values to pass a script. Changing an image breaks the SHA and requires a fresh review.