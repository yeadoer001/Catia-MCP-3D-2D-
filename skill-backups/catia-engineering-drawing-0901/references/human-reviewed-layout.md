# Human-reviewed CATIA drawing layout profile (2026-09-01)

This profile records reproducible improvements observed in the manually revised BOT_COVER_NEW drawing. It supplements the base workflow; it does not replace native CATIA annotation requirements.

## View captions

- Keep each view caption below its corresponding view.
- Compute the caption from the view's actual sheet bounding box and place it 5–15 mm below the lower edge.
- Treat CATIA COM/DrawingText units explicitly; do not reuse raw values such as `-20000` or `-120000` as millimetres.
- After placement, capture a screenshot and confirm the caption is visible and clear of dimensions.

## Dimensions

- Preserve the native dimension's measured geometry and tolerance.
- Arrange each dimension independently; use staggered offsets and, for dense radial dimensions, rotate the value/dimension line to different readable angles.
- Verify every move with `GetBoundaryBox()` and test dimension-dimension, dimension-view, and dimension-title conflicts.
- Do not infer semantic correctness from a non-overlapping box: verify witness lines still terminate on the intended edges/circles.
- Keep all explicit upper/lower tolerances after every move and read them back with `GetTolerances()`.

## Datums and GD&T

- Prefer native Datum Feature/Datum Target objects over ordinary text such as `A` or `B`.
- A datum symbol must be attached to a real edge, face, axis, or circle; record the target object and read back the attachment.
- Feature-control frames must be native `DrawingGDT` objects. Require `DrawingLeader.HeadTarget` readback and delete or report any floating frame.
- Use a conservative functional scheme only when supported by verified geometry: stable mounting plane A, principal locating axis/bore B, and a unique orthogonal locating feature C.

## Human review gate

Before completion, inspect a full-sheet screenshot at a readable window size. Confirm view captions, independent dimensions, witness-line meaning, datum attachment, GD&T attachment, title-block clearance, and actual frame containment. A safe-area API pass alone is insufficient.

## Lessons from the manual revision

The manual revision improved readability by changing dimension angles and distributing dimensions around the view. It also exposed two automation pitfalls: title positions can be corrupted by unit conversion, and ordinary text datums are weaker than native datum objects. Future automation should model these as explicit verification gates.
