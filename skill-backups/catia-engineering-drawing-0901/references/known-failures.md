# Known Failures and Mitigations

This catalog documents issues observed during CATIA MCP design tasks.
Each entry includes: symptom, trigger, root cause (or best explanation), what does NOT work, and what DOES work.

---

## KF-001: Template Drawing Recreation Erases Work

**Symptom:** Views and dimensions added to drawing disappear after a tool call.

**Trigger:** Calling `create_drawing_from_template` more than once on the same target file.

**Explanation:**
The tool creates a FRESH copy from the source template each time it runs.
Views, dimensions, and annotations from previous invocations are NOT preserved.

**Invalid mitigation attempts:**
- ❌ Trying "update" mode instead (does not exist)
- ❌ Hoping second call only updates metadata
- ❌ Saving before second call (still erased)

**Valid mitigation:**
- ✅ Call the tool EXACTLY ONCE per target drawing
- ✅ Verify Views.Count = 2 after creation
- ✅ Never call again after views/dimensions are added
- ✅ If you must restart, delete target file first

**Detection:**
- Views.Count drops from higher number back to 2
- Dimensions count suddenly zero
- Title block values reset

---

## KF-002: Wrong Three-View Tool Creates Blank Drawing

**Symptom:** Template border and title block disappear, only three views exist on blank sheet.

**Trigger:** Using `catia_create_3view_drawing_from_file` or similar legacy tool instead of `catia_add_3view_to_existing_drawing`.

**Explanation:**
Legacy tools create an ENTIRELY NEW blank CATDrawing file and put views in it.
They do NOT add views to an existing template drawing.

**Invalid mitigation attempts:**
- ❌ Trying to copy/paste views between drawings (no tool for this)
- ❌ Trying to reapply template afterwards (would erase views)
- ❌ Accepting blank drawing as "good enough"

**Valid mitigation:**
- ✅ Always use `catia_add_3view_to_existing_drawing`
- ✅ This tool ADDS to the existing drawing
- ✅ Template border and title block are preserved

**Detection:**
- Paper size might still be A0 but border missing
- No Background view with template elements
- No Main view exists
- Views count = 3 instead of 5

---

## KF-003: Pocket Volume Verification False Negative

**Symptom:** Pocket feature is created, appears in feature tree, CATIA shows no error, but volume measurement reports zero change.

**Trigger:** Creating holes with `catia_cut_circular_hole` where the sketch plane, depth direction, and feature geometry interact in a way that volume calculation becomes unreliable.

**Explanation:**
Volume verification is conservative. If it cannot CONFIRM material was removed, it reports no change.
However, the pocket may actually be fine. The feature exists, may be valid, and may cut correctly.

**Invalid mitigation attempts:**
- ❌ Deleting the feature and recreating identically (same result)
- ❌ Increasing depth beyond part thickness
- ❌ Flipping direction repeatedly (may corrupt model)

**Valid mitigation:**
- ✅ Feature created successfully: count as success
- ✅ Feature persists after update: count as success
- ✅ Volume verification failure noted but not treated as absolute failure
- ✅ Verify visually or through cross-section if possible
- ✅ Mark as PARTIAL with note about volume verification uncertainty

**Detection:**
- Feature exists in tree
- Update succeeds
- Volume delta = 0 reported
- Geometry appears correct visually

---

## KF-004: Edge Selector Unpredictability for Fillets

**Symptom:** Cannot reliably select the correct edge for fillet or chamfer creation.

**Trigger:** Any operation requiring topological edge or face selectors.

**Explanation:**
CATIA topological boundary names are not stable identifiers. Operations change the edge count and renumber edges.
Edge:1 means different things at different stages of model construction.

Also:
- New features create new edges
- Fillets themselves create new edge geometry
- Edge numbering depends on selection order, not creation order
- No reliable way to "get edge at base of boss" programmatically through current tools

**Invalid mitigation attempts:**
- ❌ Trying all edge numbers sequentially (corrupts model)
- ❌ Guessing based on expected position
- ❌ Attempting manual selection through COM script

**Valid mitigation:**
- ✅ Create fillets early when edge count is low
- ✅ Identify correct edge number before fillet call
- ✅ If cannot reliably select correct edge, SKIP the fillet
- ✅ Mark PARTIAL status, document limitation
- ✅ Note fillet missing in final report

**Detection:**
- Fillet applied to wrong edge
- Model update fails after fillet
- Cannot find edge that should exist

---

## KF-005: Strict Dimension Layout Readback Too Sensitive

**Symptom:** `auto_arrange_dimensions` reports failure, but dimensions actually moved and layout is visually acceptable.

**Trigger:** Running dimension auto-arrange with `strict_readback = true`.

**Explanation:**
The verification has very tight tolerance. Small floating point differences, slight text bounding box differences, or CATIA internal layout adjustments can cause verification to fail even when the operation was largely successful.

**Invalid mitigation attempts:**
- ❌ Deleting and recreating all dimensions (wasteful, not guaranteed)
- ❌ Running repeatedly hoping it will pass (diminishing returns)
- ❌ Disabling strict readback then lying about success

**Valid mitigation:**
- ✅ Note the strict readback failure in report
- ✅ Run `analyze_annotation_layout` to assess actual state
- ✅ Use `catia_edit_2d_drawing_dimension` with `position_space="view"` for the few colliding dimensions
- ✅ Re-read `value_boundary_box_view_mm`, then run `analyze_annotation_layout` on the same view
- ✅ Export/screenshot and perform visual verification
- ✅ If layout is visually acceptable, report the exact evidence rather than relying on the auto-arrange result

**Detection:**
- Tool reports "dimension did not reach requested position"
- But visual inspection shows dimensions did move
- Overlap analysis shows improvement or at least no regression

---

## KF-011: Generative Views Do Not Expose Selectable Contours

**Symptom:** A Front/Top/Right view visibly shows the part, but `DrawingView.GeometricElements` returns only a placeholder; associative dimensions and attached GD&T cannot be created.

**Cause:** CATIA V5 Automation does not always expose generated projection edges as real 2D objects.

**Valid mitigation:**
- ✅ Confirm that the user accepts static views.
- ✅ Materialise each required view separately with `catia_list_2d_drawing_geometry(materialize_projection_geometry=true, confirm_loss_of_3d_associativity=true)`.
- ✅ Re-enumerate geometry and use only the new real contours.
- ✅ Name the output `STATIC` and document the loss of CATPart update association.

**Invalid mitigation:**
- ❌ Claim that a pre-isolation placeholder is a selectable contour.
- ❌ Reuse an index/name captured before isolation.
- ❌ Hide the static-view limitation.

---

## KF-012: Coordinate-Only GD&T Leader Mistaken for Contour Attachment

**Symptom:** A GD&T frame looks visually close to a feature but its leader is not actually attached.

**Valid mitigation:**
- ✅ Use the exact post-isolation contour name with `require_geometry_attachment=true`.
- ✅ Supply a view-local leader point based on the geometry listing.
- ✅ Require `leader_created`, `leader_attached`, `head_target_attached`, and `attachment_method=head_target` in readback.

**Invalid mitigation:**
- ❌ Use `catia_add_gdt_note` or unassociated text as a replacement.
- ❌ Treat proximity in a screenshot as attachment proof.

---

## KF-006: Save-Close-Reopen Finds Hidden Problems

**Symptom:** Everything seems fine during creation. After save-close-reopen, things are broken or missing.

**Trigger:** Skipping the persistence verification step.

**Explanation:**
CATIA may hold objects in memory that won't serialize correctly to file.
Or update during open may fail differently than interactive update.
Only a full save → close → reopen cycle catches these.

**Invalid mitigation attempts:**
- ❌ "It worked before saving" is NOT sufficient verification
- ❌ Blaming the file system
- ❌ Skipping the reopen step to "save time"

**Valid mitigation:**
- ✅ ALWAYS perform save-close-reopen verification
- ✅ For both CATPart AND CATDrawing
- ✅ If things break on reopen, investigate and fix BEFORE declaring success
- ✅ If unrecoverable, report FAIL, not PASS

**Common things that break:**
- Feature references break
- Dimensions lose associativity
- GD&T symbols disappear
- Annotation position shifts
- Table cell values reset

---

## KF-007: Fixed Labels Overwritten in Title Block

**Symptom:** "DESIGNED:" label disappears. Designer name appears directly where the label should be. Title block structure broken.

**Trigger:** Updating title block without carefully distinguishing labels from values.

**Explanation:**
Title blocks have two types of text:
- FIXED UPPERCASE LABELS: "DESIGNED:", "CHECKED:", "DATE:" (never change)
- VALUE FIELDS: `name_designed`, `date_designed`, etc. (change per drawing)

If you modify the label instead of the value field, the title block is broken.

**Invalid mitigation attempts:**
- ❌ Trying to recreate the label from memory (will not match template style)
- ❌ Leaving it broken and hoping no one notices

**Valid mitigation:**
- ✅ Identify value fields by object_name, not by position
- ✅ Verify value field object names match expected field names
- ✅ Never modify text that matches fixed uppercase label patterns
- ✅ After update, verify labels still exist and are unchanged
- ✅ If broken before much work done, recreate template copy

**Detection:**
- Fixed label text changed
- Cannot find label text in post-modification enumeration
- Value appears directly where label should be

---

## KF-008: Source Template SHA256 Changed

**Symptom:** Source template SHA256 after task does not match before task.

**Trigger:** Any operation that modifies the source template instead of the target copy.

**Explanation:**
The source template is a company standard. It must not change during normal design tasks.
If it changes, either a tool had a bug, or the wrong file was targeted.

**Invalid mitigation attempts:**
- ❌ "It's probably fine" (it's not fine)
- ❌ Hiding the change by not reporting it
- ❌ Blaming file timestamp (SHA256 does not change from timestamp alone)

**Valid mitigation:**
- ✅ Always verify template SHA before and after
- ✅ If changed, investigate immediately
- ✅ Restore source template from backup if needed
- ✅ If cannot restore, report FAIL for template protection
- ✅ Document root cause in report

**Detection:**
- Before SHA ≠ after SHA
- File size also typically changes
- Template audit after task would reveal modifications

---

## KF-009: "80% Complete" → "PASS" Inflation

**Symptom:** Report says PASS but actually missing several required items.

**Trigger:** Using subjective "percentage complete" instead of structured checklist.

**Explanation:**
PASS means EVERY mandatory item is complete and verified.
"80% complete" does NOT equal PASS.
Missing items could be the most critical ones.

**Invalid mitigation attempts:**
- ❌ "The important stuff is done" (what's important changes)
- ❌ "The rest would be easy" (but not done)
- ❌ "GD&T would be BLOCKED anyway, so if I ignore it, I can say PASS"

**Valid mitigation:**
- ✅ Use checklist from quality rubric
- ✅ Every item gets VERIFIED/PARTIAL/FAIL/BLOCKED
- ✅ Final status determined by WORST item status, not average
- ✅ If any mandatory item BLOCKED or FAIL → overall not PASS
- ✅ Be honest: PARTIAL PASS is acceptable, does not mean the task was bad

**Detection:**
- Report claims PASS but:
  - No section view when required
  - No real GD&T when required
  - Dimensions only partially complete
  - Title block fields only partially complete
  - No save-close-reopen verification

---

## KF-010: Source Code Modified During Design Task

**Symptom:** MCP Python source code, registry, or tool definitions changed during a design task.

**Trigger:** Attempting to "fix" missing tools or bugs while executing a design task.

**Explanation:**
Design execution and tool development are separate concerns.
Modifying source during design creates unknown state.
The behavior observed after modification is not the same as what users will experience.

**Invalid mitigation attempts:**
- ❌ "It was a bug, I had to fix it" (separate task)
- ❌ "Just a small change" (still changes behavior)
- ❌ win32com scripts as workaround for missing tools

**Valid mitigation:**
- ✅ If tool is broken or missing → mark BLOCKED
- ✅ Stop design task if critical tool doesn't work
- ✅ Create separate source-fix task if needed
- ✅ Only when tool is fixed and verified, restart design task
- ✅ Never modify MCP source while executing a design job

**Detection:**
- Source file SHA changed
- File modification time changed
- git shows uncommitted changes in MCP directories

---

## General Failure Response Principles

1. **Fail fast, early:** Stop at first sign of serious problem
2. **No work stacking on broken foundation:** Fix issues before adding more features
3. **Document everything:** Every failure, attempted fix, and final resolution
4. **No cover-ups:** If something is broken, say it's broken
5. **No workaround scripts:** If MCP tool doesn't exist, mark BLOCKED
6. **Rollback cleanly:** If feature fails, ensure no orphan remains
7. **Report honestly:** PARTIAL is acceptable. Inflating PARTIAL to PASS is NOT.
