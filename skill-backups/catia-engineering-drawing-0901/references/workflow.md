# Standard CATIA Engineering Drawing Workflow

## Phase 1: Parse user design requirements

**Input:** User design brief, dimensioned sketch, reference images, existing CATPart/CATDrawing paths

**Actions:**
- List all explicitly stated dimensions and features
- Identify reasonable assumptions (document them)
- Flag missing required inputs as BLOCKED if critical

**Readback:**
- Confirm user understanding of assumptions
- Confirm what will be attempted vs deferred

**Failure handling:**
- If critical dimensions missing, stop and report BLOCKED before starting
- If starting with partial information, clearly state what is assumed

**Forbidden:**
- Do not invent dimensions out of thin air
- Do not proceed silently without documenting assumptions

---

## Phase 2: Output MCP tool execution plan

**Input:** Parsed requirements

**Actions:**
- List tools in intended execution order
- Justify choices
- Identify expected difficulties
- State what will NOT be attempted

**Readback:**
- User can adjust plan before execution begins

**Failure handling:**
- Adjust plan if user disagrees

**Forbidden:**
- No blind execution without user seeing the plan

---

## Phase 3: Create robust CATPart features

**Input:** Dimensioned requirements

**Recommended tools:**
- `catia_new_part`
- `catia_create_sketch`
- `catia_sketch_rectangle`, `catia_sketch_circle`, etc.
- `catia_pad`
- `catia_cut_circular_hole`
- `catia_add_fillet`

**Must read back:**
- Feature tree after creation
- Volume measurement after each major feature
- Confirm no failed features visible in feature tree
- Confirm no empty sketches

**Failure handling:**
- If feature fails, revert to last known good state
- Do not stack failures
- If a tool does not exist, mark BLOCKED, do not script workaround

**Forbidden:**
- win32com direct calls
- pycatia scripts
- VBA / CATScript
- Modifying MCP source to fix missing tools

---

## Phase 4: Model quality inspection

**Input:** CATPart after all features created

**Recommended tools:**
- `catia_list_features`
- `catia_update_active_part`

**Must verify:**
- Single valid solid body only
- No empty sketches
- No failed features
- All intended features exist in feature tree
- Volume > 0
- Bounding box approximates intended dimensions

**Failure handling:**
- Do not proceed to drawing if model is broken
- Fix or report as FAIL before drawing work

**Forbidden:**
- Do not hide failures behind "volume unchanged"
- Do not proceed to drawing hoping problems disappear on export

---

## Phase 5: CATPart persistence verification

**Input:** Complete CATPart

**Recommended sequence:**
1. `catia_save_document` to target path
2. `catia_close_document`
3. Verify document disappears from open documents list
4. `catia_open_document` reopening the saved file
5. `catia_list_features` to confirm all features survived
6. `catia_update_active_part` to confirm no update failures

**Must read back:**
- File exists and has non-zero size
- All features still present after reopen
- Volume measurement matches before/after
- No new failed features appear

**Failure handling:**
- If reopen corrupts features, attempt to identify what causes it
- If unrecoverable, report FAIL and describe what breaks persistence

**Forbidden:**
- Do not claim success without reopening
- Do not hide persistence failures

---

## Phase 6: Source template audit

**Input:** Source template path (typically TAISHAN standard template)

**Recommended tool:**
- `audit_drawing_template`

**Must verify:**
- Paper size
- Orientation
- Projection method (first angle / third angle)
- Views count before
- Non-system view count = 0
- Generative link count = 0
- Source template SHA256 before any operation

**Failure handling:**
- If template is not clean, report BLOCKED
- If template already has user views, confirm acceptable before proceeding

**Forbidden:**
- Do not modify source template
- Do not modify template in-place
- Always work on a copy

---

## Phase 7: Create target template copy

**Input:** Clean source template

**Recommended tool:**
- `create_drawing_from_template` invoked ONCE

**Must verify after:**
- Target CATDrawing file exists
- Views count matches expected (Main View + Background View only)
- Paper size unchanged
- Projection method unchanged
- Template still opens in CATIA

**Failure handling:**
- If this call fails, do not retry with different parameters
- Do not fall back to creating blank drawing manually
- Report BLOCKED

**Forbidden:**
- NEVER call `create_drawing_from_template` more than once on the same target
- After views exist, NEVER call it again (it may erase work)

---

## Phase 8: Add three views to existing drawing

**Input:** Target CATDrawing with only Main and Background views

**Recommended tool:**
- `catia_add_3view_to_existing_drawing`

**Must verify after:**
- Views count before = 2
- Views count after = 5
- Views added count = 3
- Front / Top / Right view names exist
- All three views have `IsGenerative = true`
- All three views have `geometry_nonempty = true`
- All views remain in the same CATDrawing
- Paper size unchanged
- Projection method unchanged

**Failure handling:**
- If wrong number of views, inspect before proceeding
- If views not generative, report PARTIAL

**Forbidden:**
- Do NOT use tools that create a NEW blank Drawing file
- Three views must live in the same CATDrawing as the template

---

## Phase 9: Create section / auxiliary views if supported

**Input:** Three view drawing complete

**Current status:** BLOCKED (no MCP tool available)

**If tool becomes available:**
- Verify cutting line position
- Verify section view boundary
- Verify section geometry is nonempty
- Verify section view remains in the same CATDrawing

**Forbidden:**
- Do not fake section views using DrawingText
- Do not use manually drawn lines to simulate section view borders

---

## Phase 10: Create manufacturing dimensions

**Input:** Complete 3D model and drawing views

**Recommended tools:**
- `catia_list_2d_drawing_geometry`
- `catia_add_2d_drawing_dimension`
- `catia_create_dimension_tolerance` when an existing dimension needs a later tolerance change

**Dimension priorities:**
1. Overall part dimensions
2. Major feature dimensions (boss diameter, hole diameter, etc.)
3. Hole center positions
4. Feature heights / depths
5. Fillets and chamfers

**Must verify:**
- Each dimension uses native DrawingDimension objects
- Each production feature dimension is tied to an enumerated projected contour
- Dimension value, tolerance upper/lower values, and placement boundary box read back correctly
- Dimension count matches creation attempts

**Generated-view geometry gate:**
1. List geometry in every target view before dimensioning.
2. If no selectable projection contours are exposed, either use a verified feature-driven fallback or, after accepting its consequence, materialise each target view with `materialize_projection_geometry=true` and `confirm_loss_of_3d_associativity=true`.
3. After materialisation, enumerate again and use only the new Line2D/Circle2D names or indices.
4. Mark the drawing `STATIC` and document that those views no longer update from the CATPart.

**Failure handling:**
- If dimension tool unavailable, mark PARTIAL
- Do NOT substitute plain DrawingText for real dimensions

**Forbidden:**
- No simulated dimensions using plain text
- No dimension values hardcoded as text notes

---

## Phase 11: Create tolerances, datums, and GD&T

**Input:** Dimensioned drawing

**Recommended tool:** `catia_create_gdt_frame`

**Verified workflow:**
1. List post-isolation geometry in the target view.
2. Choose a returned contour marked `valid_for_gdt_head_target=true`.
3. Create the native frame with its exact `attach_element`, a view-local `leader_xy`, deliberate `position_xy`, and `require_geometry_attachment=true`.
4. Require readback of `leader_created=true`, `leader_attached=true`, `head_target_attached=true`, and `attachment_method=head_target`.
5. Verify persistence after save-close-reopen.

**Datum limitation:**
- FCF datum references A/B/C are supported in the verified frame workflow.
- Independent datum-feature symbols are not verified by this skill; do not claim their existence merely because a frame contains A/B/C.

**Forbidden:**
- Do not create plain text H7, position, or tolerance values
- Do not claim "GD&T complete" if only text exists
- If only text possible, explicitly mark PARTIAL

---

## Phase 12: Replace technical requirements in target drawing

**Input:** Target CATDrawing template copy

**Recommended tools:**
- `list_drawing_text_items` first
- `set_drawing_text_items` for actual modification

**Must verify:**
- Correct text object identified (technical notes area)
- Old text saved in report
- New text matches intended content
- Readback matches request exactly
- Target drawing modified only, source template untouched

**Failure handling:**
- If cannot reliably identify the tech notes text object, mark BLOCKED
- Do not guess based on visual position

**Forbidden:**
- Never modify the source template tech notes
- Never delete title block, logo, border, or copyright text
- Never delete fixed uppercase labels

---

## Phase 13: Update title block named value fields

**Input:** Target CATDrawing

**Recommended tools:**
- `list_drawing_text_items` with table cells included
- `set_drawing_text_items` with:
  - `atomic = true`
  - `strict_readback = true`
  - `save_after_update = true`
  - `expected_old_text` for each field

**Named value fields:**
- `name_designed`
- `name_checked`
- `name_approved`
- `date_designed`
- `date_checked`
- `date_approved`
- `product_description`
- `product_number`
- `product_rev`
- `product_sheet`

**Field identification rules:**
1. Re-enumerate every time; never reuse old item_ids
2. Prefer exact object_name match (case insensitive ok, full match required)
3. Each field must have exactly one candidate
4. Never hardcode historical item_ids
5. Never guess by visual proximity

**Fixed uppercase labels to protect:**
- `DESIGNED` / `DESIGNED:`
- `CHECKED` / `CHECKED:`
- `APPROVED` / `APPROVED:`
- `DATE` / `DATE:`
- `DESCRIPTION` / `DESCRIPTION:`
- `PART NUMBER` / `PART NUMBER:`
- `REV` / `REV:`
- `SHEET` / `SHEET:`

**Important distinction:**
- Fixed uppercase = labels (do not change)
- name_*, date_*, product_* = values (update these)

---

## Phase 14: Dimension layout analysis and optimization

**Input:** Fully dimensioned drawing

**Recommended tools:**
- `analyze_annotation_layout`
- `auto_arrange_dimensions` if available
- `catia_edit_2d_drawing_dimension` for final view-local placement
- `verify_annotations_within_sheet_safe_area` for whole-sheet boundaries

**Checklist:**
- Overall dimensions placed outside feature dimensions
- Horizontal and vertical dimensions layered
- Diameter dimensions near circular features
- No dimension text covering part outline
- No severe dimension overlaps
- No dimension covering title block area
- No dimension outside sheet boundary
- No duplicate dimensioning

**Failure handling:**
- If auto-arrange fails strict verification, report PARTIAL
- Do not delete dimensions to make layout pass
- Final placement must move only the colliding native dimensions with `catia_edit_2d_drawing_dimension(position_space="view", ...)`
- Re-read each moved `value_boundary_box_view_mm` and rerun `analyze_annotation_layout` on that view
- Put legends/technical requirements in Background View with `catia_add_engineering_notes` or controlled existing text fields, then perform a whole-sheet safe-area check
- Manual screenshot/PDF review is required because text bounds remain estimated

---

## Phase 15: CATDrawing persistence verification

**Input:** Complete drawing with all annotations

**Sequence (same as CATPart):**
1. `catia_save_document`
2. `catia_close_document`
3. Verify removed from open documents
4. `catia_open_document` reopen
5. Re-enumerate all views, dimensions, texts, and table cells
6. Verify everything survived

**Must verify after reopen:**
- Paper size still correct
- Projection still correct
- All views still present and generative
- All dimensions still present
- All title block values unchanged
- All technical notes unchanged
- Fixed uppercase labels unchanged
- Border and logo intact

---

## Phase 16: Export PDF

**Input:** Verified CATDrawing

**Recommended tool:**
- `catia_export_active_drawing` with format PDF

**Must verify:**
- File exists, size > 0
- PDF opens (or at least header indicates valid PDF)
- A0 border visible
- Three views visible
- Dimension text readable
- Technical notes readable
- Title block readable
- Fixed labels unchanged

**Failure handling:**
- If PDF export fails, attempt once more
- If still fails, report FAIL for export

---

## Phase 17: Export STEP

**Input:** Verified CATPart

**Recommended tool:**
- `catia_export` with format STP

**Must verify:**
- File exists, size > 0
- Contains valid ISO-10303-21 header signature
- File opens in compatible viewer if available

**Failure handling:**
- If STEP signature invalid, retry export
- If still fails, report FAIL for STEP export

---

## Phase 18: Source template protection verification

**Input:** Same source template path as Phase 6

**Must verify:**
- Source template file size unchanged (within reason)
- Source template SHA256 identical to before Phase 7
- No backup files left next to source template
- No .mcp_template_stage_* files remain
- No .mcp_export_backup_* files remain

**Failure handling:**
- If SHA changed, report FAIL and document what happened
- Clean up temporary files if found

---

## Phase 19: Evidence-based status report

**Input:** All verification results from all phases

**Output:** Task report in markdown

**Report requirements:**
- Every claim must have evidence
- Every phase gets its own section
- VERIFIED / PARTIAL / FAIL / BLOCKED status per item
- No inflation of PARTIAL to PASS
- No hiding of BLOCKED items
- All known limitations documented
- All tool invocations documented
- All file paths documented
- SHA256 values for template before/after

---

## Phase 20: Run post-task learning loop

**Input:** Complete task report

**Process:**
1. Review what worked vs what did not
2. Identify which problems are generalizable
3. Identify which are one-time issues specific to this case
4. If generalizable and high confidence, propose skill update
5. If uncertain, leave in case study only
6. NEVER update the skill in the middle of a task
7. NEVER update the skill to paper over a real MCP defect
8. All skill updates require smoke test passing
