# Gravity V1 — current render execution authorization

The user explicitly authorized stage 2 in this conversation on **2026-12-15
(UTC+7)** and instructed: use the available cloud runtime when possible;
otherwise use GitHub `decadentnz04/planck-cut-benchmark`, falling back to
`18032010thanh-stack/robot-seed-animation-farm` if the new repository fails.

This current instruction supersedes older project notes that required every
render to run on GitHub Actions. Native Blender geometry and rendering,
reference fidelity, private reference material, and honest visual/motion QA
remain required. It does not authorize claiming a preview is a final video.

## Execution records

- Cloud runs identify `backend: cloud`, a cloud execution ID, and no GitHub
  run ID. GitHub environment variables must never be fabricated.
- When source is materialized without Git metadata, `commit` is null. The
  locked source base and the complete runtime closure identify provenance.
- GitHub runs record the actual GitHub repository, commit and run ID.
- Native render quality for the first RISE proof remains **Cycles CPU,
  16 samples, 1920 × 1080, 30 fps**. No lower-resolution substitute is used.
- The first cloud RISE evidence is bounded to frames **8058, 8066 and 8098**.
  This records the initial evidence task; broader stage-2 work remains
  authorized by the user and follows actual quality findings.

The original source snapshot `f81425d8b324f828488f6583bc0034423ad46e26` and
frozen research closures remain preserved. Cloud execution uses a new
runtime identity and does not relabel old receipts as cloud evidence.
