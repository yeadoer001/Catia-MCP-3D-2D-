# Dimensions and Dimension Layout

## Dimension Authenticity

**CRITICAL: Dimensions must be real DrawingDimension objects**

- DrawingText ≠ Dimension
- Just because text says "100 mm" does NOT mean it is a dimension
- Real dimensions have:
  - Dimension line
  - Extension lines
  - Arrowheads
  - Associativity to geometry (ideally)
  - A value that CATIA recognizes as a measurement

**How to verify:**
- Use `catia_list_2d_drawing_dimensions` before and after creation
- Read back measured value, dimension name, placement boundary box, and tolerance
- For a production feature dimension, record `association_level = A` / projected-geometry association from creation readback

**If only plain text possible:**
- Mark PARTIAL status
- Explicitly state "not real DrawingDimension objects"
- Do NOT claim "dimensions complete"

---

## Dimension Creation Order

## Default Coverage Requirement: maximum readable verified dimensioning

Unless the caller asks for a reduced set, this skill must annotate **as many verified, non-redundant manufacturing dimensions as the drawing can readably support**. A handful of representative dimensions is insufficient.

Before placing dimensions, build a feature-by-feature coverage matrix with: feature or contour; source of the nominal value (model parameter, sketch constraint, PMI, or validated projection); view; dimension type; tolerance source/value; native dimension name; and omission reason if it is not dimensioned. Retain this matrix in the task report.

The default set must cover, where present and verified:

- overall length, width, height, and every distinct wall/base/cover thickness;
- every distinct hole, bore, boss, counterbore, pocket, slot, opening, step and recess size;
- every unique hole/boss/slot position, including edge offsets, centre-to-centre pitches, pattern span and pattern count;
- every distinct radius, fillet, chamfer, draft-relevant interface and local cutout that is manufacturing-relevant;
- all feature families: dimension one repeated size once, then dimension every independent location/pitch needed to manufacture or inspect the family; and
- the datum-defining and interface features needed to make the GD&T scheme inspectable.

Do not add duplicate or closed-chain dimensions merely to increase the count. When a verified feature cannot be dimensioned natively, record the reason and use a clearly labelled Level-B overall-extents fallback only if appropriate.

Every created native dimension needs explicit upper and lower tolerance values and successful `GetTolerances()` readback. Tolerance values must come from released PMI, the caller, or an applicable standard; if none is available, apply only a design-review default and disclose it in both the drawing notes and report.

---

### Overall dimensions first
- Total length
- Total width
- Total height

### Major feature dimensions next
- Boss diameter
- Boss height
- Central hole diameter
- Base thickness

### Hole locations and sizes
- Hole diameter
- Hole center distances from origin
- Hole center distances from each other

### Detail features last
- Fillet radii
- Chamfer dimensions
- Minor feature sizes

## Projection Geometry and Association

Before creating a dimension, call `catia_list_2d_drawing_geometry(view_name=...)` and select the exact returned contour name or index.

- `catia_add_2d_drawing_dimension` supports `diameter`, `radius`, `line_length`, `line_to_line`, `center_to_line`, `center_to_center`, and distance variants on real `Line2D`/`Circle2D` contours.
- Generated CATIA views may expose only a placeholder through Automation. In that case call `catia_list_2d_drawing_geometry(materialize_projection_geometry=true, confirm_loss_of_3d_associativity=true)` separately for each required view, then enumerate it again.
- Materialisation isolates the view permanently. The output filename and technical notes must include `STATIC` and clearly say that the view no longer updates from the CATPart.
- Do not reuse contour names or indices from before isolation.
- `catia_add_linear_dimension` uses helper Point2D objects and is Level B only; use it only where a contour-associated dimension cannot be created and disclose that limitation.

---

## Dimension Placement Rules

**Layered arrangement:**
- Overall dimensions farthest from part geometry
- Feature dimensions closer in
- Dimension lines parallel where possible
- Consistent offset distance from part

**Avoid:**
- Dimension text covering part outline
- Dimension text overlapping other dimension text
- Dimensions crossing each other unnecessarily
- Dimensions covering title block area
- Dimensions entirely outside sheet boundary

**Center lines and center marks:**
- Must exist for circular features
- Must exist for hole patterns
- Must exist for axes of symmetry
- Do not dimension to hidden edges without good reason

---

## Dimension Text Standards

**Standard dimension text conventions:**
- Diameter: `Ø` prefix (e.g., Ø25)
- Radius: `R` prefix (e.g., R6)
- Hole count: `4 × Ø9 THRU` style
- Chamfer: `1 × 45°` style
- Tolerance value: directly after dimension or in tolerance box

**Avoid:**
- Writing "diameter 25" in plain text
- Writing "radius 6" in plain text
- Non-standard symbols where standard symbols exist

---

## Dimension Layout Analysis

**Tool:** `analyze_annotation_layout`

**What to inspect:**
- Text bounding box overlap detection
- Dimension-to-dimension overlap
- Text-to-dimension overlap
- Text outside sheet boundary
- Text covering title block area

**Analysis scope:**
- Optionally include dimensions
- Optionally focus on specific view
- Always analyze final state after all dimensions placed

`analyze_annotation_layout` is view-scoped. Run it for every annotated view, rather than relying on whichever view happens to be active.

## Manual Final Placement (Verified Practice)

`auto_arrange_dimensions` is useful for a first pass only. For the final drawing, place individual dimensions with `catia_edit_2d_drawing_dimension` using `position_space="view"` and view-local millimetre coordinates.

1. Add dimensions with explicit `position_x` / `position_y` where the layout is known.
2. Call `catia_list_2d_drawing_dimensions` and inspect each `value_boundary_box_view_mm`.
3. Move only the colliding values with `catia_edit_2d_drawing_dimension`.
4. Re-read the boxes and run `analyze_annotation_layout(include_dimensions=true)`.

This preserves the native dimension and its measured value; it changes presentation only. Do not use sheet coordinates unless the required placement has been deliberately transformed from the view coordinate system.

For notes and legends, use `catia_add_engineering_notes` in Background View or update an existing controlled field with `set_drawing_text_items`. Keep them in a dedicated blank region, then use `verify_annotations_within_sheet_safe_area` and visual review to confirm that they do not overlap the views or title block.

---

## Automatic Dimension Arrangement

**Tool:** `auto_arrange_dimensions`

**Parameters:**
- `align_to`: where to align (view bounds, etc.)
- `direction`: horizontal or vertical
- `atomic`: true/false
- `strict_readback`: true/false
- `spacing_mm`: gap between dimension lines

**Known sensitivity:**
- Strict readback mode has tight tolerance
- May report FAIL when layout is actually acceptable
- Visual check from PDF export is authoritative

**If auto-arrange reports failure:**
- Do not delete dimensions to pass layout check
- Fall back to manual visual verification from PDF
- Document layout quality subjectively
- Mark PARTIAL if layout issues exist but are not catastrophic

---

## Post-Auto-Arrange Recheck

**Always re-analyze after any automatic layout operation:**
1. Run `auto_arrange_dimensions`
2. Run `analyze_annotation_layout` again
3. Compare before/after
4. Verify improvement (or at least no regression)
5. Save drawing after successful layout

---

## PDF Visual Verification

**After PDF export, always check visually:**
- Can you read every dimension value?
- Are dimension leaders attached to correct features?
- Do center lines exist where needed?
- Are there any obvious overlaps?
- Does anything cross the title block?
- Are views arranged logically on the sheet?

**If PDF shows problems:**
- Go back and adjust
- Do not accept "tool said ok" if PDF clearly shows issues
- The PDF is the deliverable, not the tool return value

---

## Current Verified Capabilities

| Capability | Status | Notes |
|------------|--------|-------|
| Linear dimension creation | ✅ VERIFIED | `catia_add_linear_dimension` works |
| Contour-associated 2D dimensions | ✅ VERIFIED | `catia_add_2d_drawing_dimension` on enumerated Line2D/Circle2D |
| Diameter and radius dimensions | ✅ VERIFIED | Native `diameter` / `radius` kinds, with contour association |
| Dimension value and tolerance readback | ✅ VERIFIED | `catia_list_2d_drawing_dimensions` / creation readback |
| Final manual dimension placement | ✅ VERIFIED | `catia_edit_2d_drawing_dimension` in view-local coordinates |
| Annotation layout analysis | ✅ VERIFIED | Tool exists and runs |
| Auto dimension arrangement | ⚠️ PARTIAL | Strict readback sensitive, manual visual fallback recommended |

---

## Known Limitations

1. **No ordinate dimensioning:**
   - Not yet available via MCP
   - Linear chain is workaround

2. **Center mark / center line creation:**
   - Tool status: UNVERIFIED
   - If unavailable, mark PARTIAL

---

## Quality Thresholds

**Minimum for PASS on dimensions:**
- Complete coverage matrix: every verified, manufacturing-relevant distinct feature is dimensioned or has a justified recorded omission
- All critical manufacturing dimensions present, including envelope, location, size, thickness and interface dimensions
- Dimensions are real DrawingDimension objects
- Every native dimension has explicit upper/lower tolerance readback
- No unreadable overlaps on PDF
- No dimensions covering title block

**Acceptable for PARTIAL:**
- Critical dimensions present as real objects
- Minor overlaps exist but are readable
- Some cosmetic dimension missing

**FAIL dimension status:**
- Major manufacturing dimensions missing entirely
- Dimensions are fake using DrawingText only
- Severe overlaps make drawing unreadable
- Dimensions all placed outside sheet border
