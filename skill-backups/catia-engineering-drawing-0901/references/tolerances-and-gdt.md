# Tolerances and Geometric Dimensioning & Tolerancing

## Critical Distinction

**Having tolerance text in the technical notes is NOT the same as having real GD&T objects on the drawing.**

| Item | Real object required? | Plain text acceptable? |
|------|----------------------|-----------------------|
| Dimension tolerance value | YES | NO |
| Limit deviation values | YES | NO |
| Fit designation (H7, h6, etc.) | Preferred | Text may be acceptable in some contexts |
| Datum symbol | YES | NO |
| Feature Control Frame | YES | NO |
| Surface finish symbol | YES | NO |
| General tolerance block | Usually table object | Technical notes area OK |

---

## Dimension Tolerance Types

### 1. General tolerance note (technical notes area)
```
General tolerances ISO 2768-m
Unless otherwise specified
```
**Status:** OK as text in technical requirements area

### 2. Dimension-specific tolerance
Example: `16 ±0.10`

**Must be:**
- Actual tolerance on the dimension object
- Not free text next to dimension
- Visible when dimension is selected

**Verification:**
- Read `DrawingDimension.GetTolerances()` through creation/list readback
- Confirm upper/lower values and display mode match the requested values
- Save-close-reopen and verify tolerance survives

**If tool unavailable:**
- Mark PARTIAL
- Note that tolerance is stated in text but not on the dimension object

### 3. Limit deviations
Example: `25 +0.021 / 0` for H7 fit

**Must be:**
- Actual limit deviation values on dimension object
- Not manually typed text

**If tool unavailable:**
- Mark PARTIAL
- May still state intended fit in technical notes

---

## Datum Symbols

**Datum A, B, C identification:**
- Real datum triangle symbol attached to feature
- Letter inside square box
- Leader line pointing to datum feature

**Typical datum scheme for machined parts:**
- Datum A: Primary mounting face (largest flat surface)
- Datum B: Secondary alignment feature (center plane or axis)
- Datum C: Tertiary alignment feature (perpendicular center plane)

**Current status:**
- A separate native datum-feature-symbol creation workflow is not verified in this skill.
- `catia_create_gdt_frame` accepts datum references in a native FCF. Do not claim that this by itself created independent datum-feature symbols A/B/C.
- If separate datum symbols are a requirement, verify the dedicated tool/object exists; otherwise report the datum references as FCF references and mark the datum-symbol requirement PARTIAL.

---

## Geometric Tolerances (GD&T)

### Feature Control Frame Structure
```
[Characteristic Symbol] | [Tolerance Value] | [Datum References]
```

### Common characteristics and their symbols
| Type | Symbol |
|------|--------|
| Position | ⌖ (position symbol) |
| Perpendicularity | ⟂ (perpendicularity symbol) |
| Parallelism | ∥ (parallelism symbol) |
| Flatness | □ (flatness symbol, actually parallelogram) |
| Circularity | ○ (circle symbol) |
| Cylindricity | ⌀ (diameter symbol with two parallel lines) |
| Concentricity | ◎ (concentricity symbol) |
| Symmetry | ⌯ (symmetry symbol) |
| Circular Runout | ↗ (arrow in circle symbol) |
| Total Runout | ↗↗ (double arrow) |

### Material Condition Modifiers
- Ⓜ Maximum Material Condition
- Ⓛ Least Material Condition
- Ⓡ Regardless of Feature Size

### Verified native GD&T workflow

`catia_create_gdt_frame` creates native 2D DrawingGDT objects. The following have been verified on isolated true contours: flatness, perpendicularity, position, and parallelism.

1. Enumerate the post-isolation geometry with `catia_list_2d_drawing_geometry`.
2. Select a returned `Line2D` or `Circle2D` with `valid_for_gdt_head_target=true`.
3. Call `catia_create_gdt_frame` with the exact `attach_element`, a **view-local** `leader_xy` on/near that contour, `position_xy` in free space, and `require_geometry_attachment=true`.
4. Accept contour attachment only when the readback includes all of: `leader_created=true`, `leader_attached=true`, `head_target_attached=true`, and `attachment_method="head_target"`.

If the isolated-contour macro probe warns or fails but CATIA's `DrawingLeader.HeadTarget` readback is true, record the warning but treat the attachment readback as authoritative. If no valid contour is available, do not imitate attachment with a coordinate-only leader.

Numerical values without supplied PMI, model requirements, or an applicable standard are design-review defaults. State that condition in technical notes; do not present them as released manufacturing intent.

### Default GD&T coverage requirement

Unless the caller supplies a narrower datum plan, create the fullest defensible, non-redundant GD&T package supported by verified functional geometry and record its coverage matrix. It must include, when the relevant contours exist:

- flatness on the largest stable support/mounting plane (datum A candidate);
- orientation control (perpendicularity or parallelism, as functional geometry dictates) for each principal mating plane, upright wall, major axis or locating axis relative to the datum scheme; and
- position control for every independent mounting/locating feature family, with one frame for each distinct functional pattern or location scheme.

Select datum A from the largest stable support plane, B from the principal locating axis/bore or orthogonal functional face, and C from a unique locating feature or orthogonal face only when these are verified. Attach every frame to a returned valid Line2D/Circle2D contour and require the full head-target readback. Do not substitute text or create arbitrary duplicate frames merely to increase coverage.

If numerical requirements are absent, label all numerical GD&T values in the drawing and report as design-review defaults requiring confirmation.

---

## Surface Finish / Roughness

### Standard symbols
- Ra value with removal: standard roughness symbol with tick
- Ra value without removal: circle on roughness symbol
- Any other surface treatment specification

### Current status
- MCP tool: UNKNOWN / NOT ATTEMPTED
- Verify tool availability before claiming capability
- If unavailable, mark PARTIAL

---

## Chamfer and Thread Notes

### Chamfer callout
`1 × 45°` style
- May be leader-attached dimension OR text note
- Prefer dimension object if available

### Thread callout
`M8 × 1.25 6H` style
- Typically text note with leader
- Verify tool supports thread annotations

---

## Reporting Requirements

### What must be explicitly stated in final report:
1. **Exactly which tolerances were created as real objects**
2. **Which datums exist as real datum symbols**
3. **Which GD&T frames exist as real Feature Control Frames**
4. **Which items are only present as text notes**
5. **Which required items are completely missing**

### What must NOT be done:
- Do NOT claim "GD&T complete" if only text exists
- Do NOT claim "datums established" if no datum symbols
- Do NOT use "technical notes mention tolerances" as proof of dimension tolerance
- Do NOT inflate PARTIAL to PASS because you mentioned it in text

### Acceptable PARTIAL scenario:
```
✓ Central hole dimension: Ø25 (real DrawingDimension object)
⚠️ H7 fit: stated in technical notes, no real tolerance object
⚠️ Datum A: text description only, no real datum symbol
⚠️ Position tolerance: text description only, no real FCF
```

### BLOCKED scenario:
```
⚠️ Independent datum-feature symbols are not verified
⚠️ Position tolerance uses FCF datum references only
Task may complete native FCFs but must report the datum-symbol limitation
```

---

## Persistence Verification

**All tolerance/GD&T objects must survive save-close-reopen:**
1. Create all tolerances and GD&T
2. Save CATDrawing
3. Close CATDrawing
4. Reopen CATDrawing
5. Re-enumerate and verify each tolerance/GD&T object still exists
6. Verify properties unchanged

**Why verify:**
- Some objects may not save correctly in certain CATIA versions
- Associativity may break on save
- Objects in certain views may have persistence issues

**If objects disappear on reopen:**
- Mark FAIL for that tolerance/GD&T item
- Document the regression
- Do NOT claim PASS based on before-save state only
