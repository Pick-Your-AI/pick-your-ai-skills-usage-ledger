# Generated Image Provenance

This file records provenance for generated image assets in `Pick-Your-AI/pick-your-ai-skills-usage-ledger`, following [`pick-your-ai-brand-kit/imagery.md`](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/blob/main/imagery.md#provenance-required-for-every-generated-image) and `github-showcase-skill` art-direction rules.

## assets/icon.png
- **Used in:** Repository icon (`assets/icon.png`), composited by `showcase.py` into `docs/images/banner.png`, `docs/images/card.svg`, and the repository social preview.
- **Date:** 2026-12-18 (UTC)
- **Tool and model:** Codex CLI 0.178.0 / `gpt-6.2-astra` (`image_gen.generation`, C2PA `ChatGPT gpt-image`)
- **Seed:** not supported
- **Reference images:** none
- **Alt text:** Illustration: a vertical accounting ledger book in brand teal with three horizontal lines above three ascending bar outlines and one amber dot above the tallest bar.
- **Prompt:** (verbatim, fenced)

```text
Use your image generation capability to create ONE image. Do not create, modify, or inspect any files.

NEON NIGHT REPO ICON · Pick-Your-AI/pick-your-ai-skills-usage-ledger

Create one square 1024 × 1024 px image of a single repository glyph.
Use a simple flat geometric silhouette with crisp vector-style strokes and one small accent spark.
Fill the entire background with one perfectly flat, untextured #F0FDFA colour: no vignette, texture, gradient, shadow, floor or glow in the background. Keep the glyph inside the central 688 × 688 px square.
Size class TALL: spans close to the full 688 px height and is about 400 to 600 px wide.

GLYPH: Open accounting ledger with rising bar columns. A tall vertical ledger book seen straight-on with a simple spine edge on the left, three clean horizontal rule lines across the upper half, and three ascending vertical bar outlines of different heights anchored to a baseline across the lower half. Flat geometric shapes, even stroke weight, nothing else.
SPARK PLACEMENT: One small filled circle dot floating directly above the tallest vertical bar.
PALETTE: flat outline #0F766E; one filled spark dot in #B45309; perfectly flat background #F0FDFA.
The spark is the only filled shape and the only element in #B45309; keep the glyph outline in #0F766E so the spark remains distinct at small sizes.

No text, letters, numbers, words, logos, brand marks, human figures, faces, robots, brains, violet/purple tones, neon glow, gradients, 3D shading, drop shadows, frames, tiles, or third-party IP. Nothing within the outer 15% margin.

Produce one image.
Render as a flat glyph in the light-surface inks (#0F766E and #B45309 on #F0FDFA), without a tile or glow, crisp edges, uniform stroke width, no noise or paper grain. Do not render the repository name in the image.
```

- **Images requested:** 1 image per invocation across 4 serial single-image invocations; **selected:** 1 (reason: first candidate passing all 12 strict automated QA checks — 5.17:1 contrast on `#F0FDFA`, ΔE 5.0 family ink, clean OCR — with clean rounded-corner ledger silhouette and crisp 48 px readability).
  - Candidate 1 (**selected**): session `01a286dd-253a-7e10-96e3-bb91576ee369`, `$CODEX_HOME/generated_images/01a286dd-253a-7e10-96e3-bb91576ee369/exec-83e0cd2a-7c20-4c04-847a-09fcaf8eddfa.png`
  - Candidate 2 (passing backup, not selected — candidate 1 selected first in generation order): session `01a286dd-7873-7021-9477-be5fee854e75`, `$CODEX_HOME/generated_images/01a286dd-7873-7021-9477-be5fee854e75/exec-5561f006-c678-46fa-b998-839bac6e858e.png`
  - Candidate 3 (passing backup, not selected — candidate 1 selected first in generation order): session `01a286dd-d963-7fe2-bafa-00f976803565`, `$CODEX_HOME/generated_images/01a286dd-d963-7fe2-bafa-00f976803565/exec-b49204ba-5660-4fcd-94e1-15ae772b6516.png`
  - Candidate 4 (passing backup, not selected — candidate 1 selected first in generation order): session `01a286de-4284-77f2-942e-6495998c6969`, `$CODEX_HOME/generated_images/01a286de-4284-77f2-942e-6495998c6969/exec-4d152e19-0ff9-4a91-82f3-052c0e1f0a61.png`
- **Post-processing:** `showcase.py 1.0.0 content icon normalize --ground auto --strict --min-contrast 4.5 --ocr` (keyed `#E8FAF8` to transparent, trimmed `[311, 228, 944, 1027]`, Lanczos resized to 688 px longest side inside 1024×1024 RGBA); output sha256 `17b54bfc8b73bcbb28158adc96350425fcaab496db8b14d3f5541556f1aef6f0`; size `141.5 KB` (`144,910` bytes).
- **Originals:** Kept outside the repository under local `$CODEX_HOME/generated_images/`; only the normalized `assets/icon.png` is committed.
