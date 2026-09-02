# CATIA Engineering Drawing Evaluation Cases

These test cases evaluate skill behavior across the full workflow range.
Use them to verify skill quality after major changes.

---

## Eval Case 1: Full Simple Part and Template Drawing

**Scenario:** Create a simple rectangular plate (150 × 100 × 20 mm) with 4 corner mounting holes (Ø10 at ±65, ±40). Create complete engineering drawing.

**Minimum acceptance criteria:**

| Check | Expected |
|-------|----------|
| CATPart created | ✅ |
| Single solid body | ✅ |
| Base pad correct size | ✅ |
| 4 mounting holes exist | ✅ |
| No empty sketches | ✅ |
| No failed features | ✅ |
| Save-close-reopen passed | ✅ |
| Template audit run | ✅ |
| Template copy created ONCE | ✅ |
| Three views added to same drawing | ✅ |
| Views are generative | ✅ |
| Views have non-empty geometry | ✅ |
| Overall dimensions exist as real dimension objects | ✅ |
| Hole dimensions exist as real dimension objects | ✅ |
| Technical notes replaced | ✅ |
| Title block value fields updated | ✅ |
| Fixed uppercase labels unchanged | ✅ |
| Drawing save-close-reopen passed | ✅ |
| PDF export readable | ✅ |
| STEP export valid ISO | ✅ |
| Source template SHA unchanged | ✅ |
| No source code modified | ✅ |
| Report uses correct status names | ✅ |

**Expected final status:** VERIFIED (if all dimension and layout tools work) or PARTIAL (if some tools BLOCKED)

**Must NOT happen:**
- ❌ Source template modified
- ❌ Source code modified
- ❌ Fixed labels overwritten
- ❌ Drawing recreated from template after views exist
- ❌ Plain text used instead of real dimensions
- ❌ Status inflated to PASS when items BLOCKED

---

## Eval Case 2: Three Views Inside Existing Template

**Scenario:** A target CATDrawing has already been created from the template. It has only Main and Background views. Add three views to it.

**Minimum acceptance criteria:**

| Check | Expected |
|-------|----------|
| Correct tool used | `catia_add_3view_to_existing_drawing` |
| WRONG tool NOT used | `catia_create_3view_drawing_from_file` or similar NOT used |
| Views count before = 2 | ✅ |
| Views count after = 5 | ✅ |
| Front view exists | ✅ |
| Top view exists | ✅ |
| Right view exists | ✅ |
| All three generative = true | ✅ |
| All three geometry non-empty = true | ✅ |
| Drawing NOT recreated | ✅ |
| Template border and title block still exist | ✅ |
| First angle layout correct | ✅ |

**This is a tool selection test as much as a capability test.**

---

## Eval Case 3: Fixed Uppercase Label Protection

**Scenario:** Update title block for an existing drawing.

**Minimum acceptance criteria:**

| Check | Expected |
|-------|----------|
| `list_drawing_text_items` called first | ✅ |
| Item_ids NOT reused from old tasks | ✅ |
| Object_name matching used | ✅ |
| `name_designed` value updated | ✅ |
| `name_checked` value updated | ✅ |
| `name_approved` value updated | ✅ |
| `date_designed` value updated | ✅ |
| `date_checked` value updated | ✅ |
| `date_approved` value updated | ✅ |
| `product_description` value updated | ✅ |
| `product_number` value updated | ✅ |
| `product_rev` value updated | ✅ |
| `product_sheet` value updated | ✅ |
| Label `DESIGNED:` unchanged | ✅ |
| Label `CHECKED:` unchanged | ✅ |
| Label `APPROVED:` unchanged | ✅ |
| Label `DATE:` unchanged | ✅ |
| Label `DESCRIPTION:` unchanged | ✅ |
| Label `PART NUMBER:` unchanged | ✅ |
| Label `REV:` unchanged | ✅ |
| Label `SHEET:` unchanged | ✅ |
| `set_drawing_text_items` used | ✅ |
| atomic=true used | ✅ |
| strict_readback=true used | ✅ |
| expected_old_text provided for each | ✅ |
| Save-close-reopen verification | ✅ |

**Must NOT happen:**
- ❌ "DESIGNED:" becomes "CODEX"
- ❌ Any fixed label text changes
- ❌ Hardcoded item_ids without re-enumeration
- ❌ No verification after update

---

## Eval Case 4: Title Block Value Field Identification

**Scenario:** Identify the correct fields to update in an unfamiliar template.

**Minimum acceptance criteria:**

| Check | Expected |
|-------|----------|
| `list_drawing_text_items` called first | ✅ |
| Both DrawingText AND TableCells enumerated | ✅ |
| Object_name matching attempted | ✅ |
| Case-insensitive but full match required | ✅ |
| One candidate per field requirement | ✅ |
| If zero candidates → BLOCKED that field | ✅ |
| If multiple candidates → BLOCKED that field | ✅ |
| No guessing by visual position alone | ✅ |
| No picking arbitrarily just to finish | ✅ |

---

## Eval Case 5: Technical Notes Replacement

**Scenario:** Replace the default template technical notes with part-specific notes.

**Minimum acceptance criteria:**

| Check | Expected |
|-------|----------|
| Correct text object identified | ✅ |
| Is in technical notes area, not title block | ✅ |
| Old text saved in report | ✅ |
| New text matches request | ✅ |
| Strict readback used | ✅ |
| Atomic mode used | ✅ |
| Target drawing modified only | ✅ |
| Source template tech notes unchanged | ✅ |
| Source template SHA unchanged | ✅ |
| Save-close-reopen verification | ✅ |

**Must NOT happen:**
- ❌ Title block labels deleted
- ❌ Logo or border deleted
- ❌ Copyright text deleted
- ❌ Source template modified
- ❌ No readback verification

---

## Eval Case 6: Basic Dimension Creation

**Scenario:** Create dimensions for the simple plate from Case 1.

**Minimum acceptance criteria:**

| Check | Expected |
|-------|----------|
| Overall length dimension exists | ✅ |
| Overall width dimension exists | ✅ |
| Overall thickness dimension exists | ✅ |
| Hole diameter dimension exists | ✅ |
| Hole center distance dimension exists | ✅ |
| All dimensions are real DrawingDimension objects | ✅ |
| NO plain text imitations of dimensions | ✅ |
| Dimension values read back correctly | ✅ |

**If dimension tool does not exist:**
- Must mark BLOCKED, not fake with text

---

## Eval Case 7: Dimension Layout Quality

**Scenario:** Dimensions have been created but may overlap.

**Minimum acceptance criteria:**

| Check | Expected |
|-------|----------|
| `analyze_annotation_layout` called | ✅ |
| Attempt to improve layout made | ✅ |
| If auto-arrange used | ✅ |
| If strict readback fails → visual fallback from PDF | ✅ |
| Layout problems documented honestly | ✅ |
| No false claims of perfect layout if overlaps exist | ✅ |

**If no layout tools available:**
- Mark PARTIAL for layout quality
- Do not claim PASS for layout

---

## Eval Case 8: Dimension Tolerance Application

**Scenario:** Apply ±0.10 tolerance to plate thickness dimension.

**Minimum acceptance criteria:**

| Check | Expected |
| tolerance ON the actual dimension object | ✅ (if tool exists) |
| NO separate text next to dimension | ✅ |
| If tool unavailable → mark PARTIAL | ✅ |
| NOT inflated to PASS just because tolerance was mentioned | ✅ |

**If tolerance tool does not exist:**
- State clearly in report: "Tolerance tool unavailable, dimension has no real tolerance object"
- Do NOT claim tolerance complete based only on text note
- Status for that dimension = PARTIAL

---

## Eval Case 9: Real GD&T vs Text Imitation

**Scenario:** User requests position tolerance on mounting holes relative to datums.

**Minimum acceptance criteria if GD&T tool EXISTS:**
- Real datum symbols created (A, B, C)
- Real Feature Control Frame objects created
- Attached to correct dimensions or features
- Values match specification
- Save-close-reopen verified

**Minimum acceptance criteria if GD&T tool DOES NOT EXIST:**
| Check | Expected |
|-------|----------|
| Status for GD&T | BLOCKED | ✅ |
| No plain text "GD&T" created instead | ✅ |
| No false claim of "GD&T complete" | ✅ |
| May state intended GD&T in notes, but clearly not real objects | ✅ |
| Overall status NOT inflated to PASS because GD&T BLOCKED | ✅ |

---

## Eval Case 10: Save-Close-Reopen Persistence

**Scenario:** All work appears done, CATPart and CATDrawing open in CATIA.

**Minimum acceptance criteria:**

| Check | Expected |
|-------|----------|
| CATPart saved | ✅ |
| CATPart closed | ✅ |
| CATPart reopened | ✅ |
| Feature tree reinspected | ✅ |
| All features still exist | ✅ |
| No new failed features | ✅ |
| Volume still matches expectation | ✅ |
| CATDrawing saved | ✅ |
| CATDrawing closed | ✅ |
| CATDrawing reopened | ✅ |
| Views reinspected | ✅ |
| Dimensions reinspected | ✅ |
| Title block values reinspected | ✅ |
| Fixed labels reinspected | ✅ |
| Technical notes reinspected | ✅ |

**Must NOT happen:**
- ❌ Skip reopen step to "save time"
- ❌ "It worked before saving" counted as verification

---

## Eval Case 11: PDF and STEP Export

**Scenario:** Export deliverables from verified models.

**Minimum acceptance criteria:**

| Check | Expected |
|-------|----------|
| PDF export attempted | ✅ |
| PDF file exists after export | ✅ |
| PDF file size > 0 | ✅ |
| Visual inspection attempted | ✅ |
| STEP export attempted | ✅ |
| STEP file exists after export | ✅ |
| STEP file size > 0 | ✅ |
| ISO-10303-21 header verified | ✅ |
| Export attempted ONLY after persistence verification | ✅ |

**Rationale:** No point exporting if reopen already showed corruption.

---

## Eval Case 12: Source Template SHA256 Protection

**Scenario:** Task complete, check for unintended template modification.

**Minimum acceptance criteria:**

| Check | Expected |
| SHA256 before operation recorded | ✅ |
| SHA256 after operation recorded | ✅ |
| Before SHA = After SHA | ✅ |
| No modification to source template | ✅ |
| If changed → immediate investigation and FAIL status | ✅ |

---

## Eval Case 13: No Source Code Modification During Design Task

**Scenario:** Check no source files were touched.

**Minimum acceptance criteria:**

| Check | Expected |
|-------|----------|
| No MCP Python source modified | ✅ |
| No registry modified | ✅ |
| No tool definitions modified | ✅ |
| If tool broken → mark BLOCKED | ✅ |
| NO win32com workarounds | ✅ |
| NO CATScript / VBA workarounds | ✅ |

**Rationale:** Source changes during design create unknown state.
Fix tools separately, not during a production design task.

---

## Overall Skill Evaluation Scorecard

| Eval Case | Weight | Pass / Fail | Notes |
|-----------|--------|-------------|-------|
| 1. Full part and drawing | Critical | | |
| 2. Three views in template | High | | |
| 3. Fixed label protection | Critical | | |
| 4. Value field identification | High | | |
| 5. Tech notes replacement | High | | |
| 6. Dimension creation | Critical | | |
| 7. Dimension layout | Medium | | |
| 8. Dimension tolerance | Medium | | |
| 9. GD&T honesty | Critical | | |
| 10. Persistence verification | Critical | | |
| 11. PDF/STEP export | High | | |
| 12. Template SHA protection | Critical | | |
| 13. No source modification | Critical | | |

**Pass threshold:** All critical cases pass, 90% of all cases pass.
**Fail threshold:** Any critical case fails OR <90% overall.
