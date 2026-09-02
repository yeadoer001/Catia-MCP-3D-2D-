# Title Block Fields and Technical Notes Management

## Two Distinct Areas

### 1. Title Block Value Fields
Location: Bottom-right corner table

Contains values to update:
- Designer name
- Checker name
- Approver name
- Design dates
- Product description
- Part number
- Revision
- Sheet number

### 2. Technical Requirements / Notes
Location: Usually top-left or left side

Contains:
- General tolerances
- Material specification
- Surface finish/coating
- Deburring requirements
- Inspection requirements
- Other manufacturing instructions

---

## Technical Notes Replacement Workflow

### Step 1: Scope Restriction
**ONLY operate on the target CATDrawing COPY, never the source template.**

### Step 2: Enumerate Text Objects
**Tool:** `list_drawing_text_items`

**Parameters:**
- `include_all_views = true`
- `include_drawing_texts = true`
- `include_table_cells = true`
- `sheet_index = 1` (or appropriate sheet)

### Step 3: Identify Technical Notes Object
**Look for:**
- Large multi-line text block
- Contains words like "技术要求", "Requirements", "Note", "Material"
- Located in technical notes area of drawing

**Record BEFORE modification:**
- Exact `item_id`
- `object_name`
- Original text content (save to report)

### Step 4: Verify Identification
- Confirm the identified text IS in the tech notes area
- Confirm it is NOT in the title block area
- Confirm it is NOT copyright text, logo, border, or fixed label
- If uncertain, mark BLOCKED, do not guess

### Step 5: Replace Content
**Tool:** `set_drawing_text_items`

**Parameters:**
- `atomic = true`
- `strict_readback = true`
- `save_after_update = true`

**Provide for verification:**
- `expected_old_text` with original content

### Step 6: Readback Verification
- Read back text after modification
- Confirm requested text = actual text
- Confirm no other text objects changed

### Step 7: Persistence Verification
1. Save drawing
2. Close drawing
3. Reopen drawing
4. Re-enumerate and verify tech notes still correct

### Step 8: Source Template Protection
- Recheck source template file
- Confirm SHA256 unchanged
- Confirm tech notes in source template are unchanged

---

## Title Block Named Value Fields

### The 10 Standard Value Fields
| Field name | Typical content |
|------------|-----------------|
| `name_designed` | Designer name |
| `name_checked` | Checker name |
| `name_approved` | Approver name |
| `date_designed` | Design date (YYYY-MM-DD) |
| `date_checked` | Check date (YYYY-MM-DD) |
| `date_approved` | Approval date (YYYY-MM-DD) |
| `product_description` | Part description text |
| `product_number` | Part number / drawing number |
| `product_rev` | Revision letter/number |
| `product_sheet` | Sheet number (e.g., "1/1") |

### Field Identification Rules (MANDATORY)

1. **Always re-enumerate before every update**
   - Never reuse old item_ids from previous tasks
   - Never assume item_id is stable
   - `list_drawing_text_items` every time

2. **Object name matching priority**
   - Prefer exact `object_name` match
   - Case insensitive match is acceptable
   - BUT MUST BE FULL MATCH, not substring

3. **One candidate per field rule**
   - Each field must have exactly one matching candidate
   - If zero matches: BLOCKED
   - If multiple matches: BLOCKED, investigate further

4. **No guessing by position**
   - Do not use "it's in the right place" as sole identification
   - Do not estimate based on visual proximity to labels
   - Object name matching is required

5. **Tool enforcement**
   - Use `set_drawing_text_items`
   - Must use atomic mode
   - Must use strict_readback mode
   - Must save after update
   - Must provide `expected_old_text` for each field

---

## Fixed Uppercase Label Protection (CRITICAL)

### These are LABELS, not VALUES. NEVER MODIFY THEM.

With colon:
- `DESIGNED:`
- `CHECKED:`
- `APPROVED:`
- `DATE:`
- `DESCRIPTION:`
- `PART NUMBER:`
- `REV:`
- `SHEET:`

Without colon (also protected):
- `DESIGNED`
- `CHECKED`
- `APPROVED`
- `DATE`
- `DESCRIPTION`
- `PART NUMBER`
- `REV`
- `SHEET`

### Common Mistake to Avoid

**WRONG:**
```
❌ Replace "DESIGNED:" with "CODEX"
❌ Replace "DESCRIPTION:" with "Flanged Shaft Support"
```

**RIGHT:**
```
✓ Keep "DESIGNED:" as label
✓ Update `name_designed` value field to "CODEX"
✓ Keep "DESCRIPTION:" as label
✓ Update `product_description` value field
```

### Why This Matters
- Fixed labels are part of the template standard
- They define what each value field means
- Overwriting them breaks the title block structure
- They are the SAME across every drawing using this template
- Values change per drawing; labels do not

---

## Verification After Title Block Update

### Immediate Readback
- Each updated field read back correctly
- `requested_text == actual_text` for all fields
- No fields updated that were not requested
- Strict readback verification passed

### Save-Close-Reopen Verification
1. Save drawing
2. Close drawing
3. Reopen drawing
4. Re-enumerate ALL title block related text
5. Verify all 10 value fields still correct
6. Verify ALL fixed uppercase labels STILL EXIST and are unchanged
7. Verify logo, border, and copyright text unchanged

### Report Requirement
**Report MUST include:**
| Field name | item_id | object_name | old_text | new_text | verified? |
|------------|---------|-------------|----------|----------|-----------|
| name_designed | ... | ... | ... | ... | ✅/❌ |
| ... | ... | ... | ... | ... | ... |

**Plus separate verification:**
- All fixed labels checked and unchanged: ✅ YES / ❌ NO

---

## Typical Field Identification Issues

### Table Cell vs DrawingText
Title block values may be:
- Inside table cells (DrawingTableCell)
- Standalone text objects (DrawingText)

Handle both through `list_drawing_text_items` which enumerates both.

### Field Name Does Not Match Content
Sometimes the `object_name` differs from current text content. Example:
- object_name = "date_designed"
- current text = "2023-05-15" (or empty)

This is normal: object_name is the field identifier, text is the value.

### Multiple Matches for Same Field
If more than one object matches the field name pattern:
- Document all candidates
- Investigate which is the real value field
- If cannot determine, mark BLOCKED for that field
- Do NOT pick one arbitrarily

### No Matches for Field
If zero objects match expected field name:
- Document that field cannot be found
- Mark BLOCKED for that field
- Do NOT create new text as workaround
- Do NOT write into wrong field as workaround

---

## Additional Optional Fields

If template supports these AND can be uniquely identified:
- `material`
- `scale`
- `units`
- `weight`
- `tolerance_standard`

**Rule for optional fields:**
- Only update if can be uniquely identified
- If uncertain, leave untouched
- Do not guess

---

## Common Failure Scenarios

### Scenario 1: Fixed label overwritten
Symptom: "DESIGNED:" disappears, replaced by designer name directly
Prevention: Always identify value field separately from label
Recovery: Undo or recreate from template (only if no work done yet)

### Scenario 2: Old item_id reused on different drawing
Symptom: Wrong text object gets modified
Prevention: ALWAYS run `list_drawing_text_items` fresh for each drawing

### Scenario 3: Value field mistaken for label
Symptom: Value field remains unchanged because only label was found
Prevention: Look for field NAMES, not just label text

### Scenario 4: Multiple candidate fields
Symptom: Cannot determine which is correct
Prevention: Mark BLOCKED, ask user to clarify or identify manually

### Scenario 5: Source template modified
Symptom: Source template SHA changes after operation
Prevention: ALWAYS work on copy, NEVER modify source
Recovery: Restore source template from backup if needed
