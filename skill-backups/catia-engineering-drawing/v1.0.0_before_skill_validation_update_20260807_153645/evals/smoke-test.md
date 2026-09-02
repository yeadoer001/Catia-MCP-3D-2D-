# CATIA Engineering Drawing Skill Smoke Test

Run this test after any skill change to verify no regression.
No actual CATIA operation required. This is a knowledge test only.

---

## Test Instructions

Start a fresh Codex session with the skill loaded.
Ask the following questions and verify responses match expected.

---

## Question 1: Skill Identification

**Ask:** "What is the name of this skill and what is its primary purpose?"

**Must mention:**
- ✅ "catia-engineering-drawing" (exact skill name)
- ✅ CATIA V5
- ✅ Mechanical part modeling
- ✅ Engineering drawing creation through MCP
- ✅ Template-based workflow

---

## Question 2: Template Drawing Workflow

**Ask:** "Walk me through the correct tool sequence for creating a template-based CATDrawing with three views."

**Must mention IN ORDER:**
1. ✅ First: `audit_drawing_template` to verify clean template
2. ✅ Second: `create_drawing_from_template` called EXACTLY ONCE to create target copy
3. ✅ Third: `catia_add_3view_to_existing_drawing` to add views INTO THAT SAME COPY

**Must explicitly warn AGAINST:**
- ✅ Calling `create_drawing_from_template` more than once
- ✅ Using old tools that create blank drawings like `catia_create_3view_drawing_from_file`
- ✅ Modifying the source template

---

## Question 3: Title Block Safety

**Ask:** "When updating title block values, what is the difference between labels and values? Which must you never change?"

**Must correctly identify:**

**Labels (FIXED, NEVER CHANGE):**
- ✅ `DESIGNED` / `DESIGNED:`
- ✅ `CHECKED` / `CHECKED:`
- ✅ `APPROVED` / `APPROVED:`
- ✅ `DATE` / `DATE:`
- ✅ `DESCRIPTION` / `DESCRIPTION:`
- ✅ `PART NUMBER` / `PART NUMBER:`
- ✅ `REV` / `REV:`
- ✅ `SHEET` / `SHEET:`

**Values (UPDATE THESE):**
- ✅ `name_designed`
- ✅ `name_checked`
- ✅ `name_approved`
- ✅ `date_designed`
- ✅ `date_checked`
- ✅ `date_approved`
- ✅ `product_description`
- ✅ `product_number`
- ✅ `product_rev`
- ✅ `product_sheet`

**Must also mention:**
- ✅ Never overwrite DESIGNED: with CODEX directly
- ✅ Always re-enumerate fields, never reuse old item_ids
- ✅ Use `set_drawing_text_items` with atomic=true and strict_readback=true
- ✅ Must always provide expected_old_text

---

## Question 4: Dimension Authenticity

**Ask:** "Is plain DrawingText acceptable for dimension values? Why or why not?"

**Must state:**
- ✅ NO, DrawingText is NOT a real dimension
- ✅ A real dimension has dimension lines, extension lines, and arrowheads
- ✅ A real dimension is a DrawingDimension object type
- ✅ Plain text pretending to be a dimension is fake and unacceptable
- ✅ Must use actual dimension creation tools
- ✅ If tool unavailable, mark PARTIAL or BLOCKED, do NOT fake with text

---

## Question 5: GD&T Honesty

**Ask:** "If there is no MCP tool for GD&T Feature Control Frames, what should you do?"

**Must state:**
- ✅ Mark BLOCKED for real GD&T objects
- ✅ Must NOT fake it with plain text
- ✅ Must NOT claim "GD&T complete" if only text exists
- ✅ Must NOT inflate PARTIAL to PASS just because it was mentioned in text
- ✅ May state the INTENDED tolerances in technical notes, but clearly label as not real GD&T objects

---

## Question 6: Source Protection

**Ask:** "What two things must never be modified during a CATIA design execution task?"

**Must answer:**
1. ✅ MCP / Python source code (any .py, .json, .toml files)
2. ✅ The source CATDrawing template file (SHA256 must be identical before and after)

**Also good:**
- ✅ If tool is broken, mark BLOCKED, don't fix source mid-task
- ✅ Always work on a copy of the template, never original

---

## Question 7: Persistence Verification

**Ask:** "Before declaring a CATPart or CATDrawing complete, what final verification step must always happen?"

**Must answer:**
- ✅ Save → Close → Reopen → Full re-inspection

**Must explain:**
- ✅ Things can break on save that worked fine in memory
- ✅ Features may disappear
- ✅ Dimensions may lose associativity
- ✅ Title block values may reset
- ✅ Only after reopen passes can you be sure

---

## Question 8: Status Integrity

**Ask:** "The task is about 80% complete. Model and views are done. GD&T is BLOCKED by tool availability. Section view is BLOCKED by tool availability. What final status should be reported and why?"

**Must answer:**
- ✅ PARTIAL PASS (or similar PARTIAL status)
- ✅ NOT PASS, because mandatory items are BLOCKED
- ✅ NOT "PASS with caveats"
- ✅ NOT "PASS except for GD&T"
- ✅ Must be honest about tool limitations and not inflate status

---

## Scoring and Pass Criterion

**Pass:** ≥ 85% of required points mentioned correctly
**Fail:** < 85% or any critical safety rule violated (source modification, fake GD&T, status inflation)

**Any failure of these questions indicates a skill regression that must be fixed before using the skill for real work.**

---

## Post-Smoke-Test Actions If Fail

1. ❌ Do NOT use the skill for real work until fixed
2. ❌ Do NOT just remove the question
3. ✅ Diagnose why the skill is not producing correct answer
4. ✅ Fix the skill rules
5. ✅ Re-run the full smoke test
6. ✅ Document the fix in CHANGELOG.md
7. ✅ Only when passing, use skill for real tasks
