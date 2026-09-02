# Quality Rubric and Status Determination

## Status Definitions

### PASS
All must-pass items have object-level, file-level, or visual evidence of completion.

**Required for PASS:**
- ✅ CATPart modeling successful with single solid body
- ✅ All intended features exist in feature tree
- ✅ No empty sketches or failed features
- ✅ CATPart save-close-reopen verification PASSED
- ✅ CATDrawing created from correct template
- ✅ Template audit PASSED (clean, correct paper, correct projection)
- ✅ Three views exist and are generative with non-empty geometry
- ✅ Same drawing contains both template AND views
- ✅ Coverage matrix demonstrates that every verified, manufacturing-relevant distinct feature is dimensioned or has a justified omission
- ✅ All native dimensions have explicit tolerance readback
- ✅ Dimension layout is readable (no catastrophic overlaps)
- ✅ Technical requirements fully updated
- ✅ Title block value fields all updated
- ✅ Fixed uppercase labels all protected and unchanged
- ✅ CATDrawing save-close-reopen verification PASSED
- ✅ PDF export successful and readable
- ✅ STEP export successful with valid ISO-10303-21 signature
- ✅ Source template SHA256 unchanged
- ✅ No MCP source code modified
- ✅ No temporary files left behind
- ✅ Status consistency errors = 0

**Important:** "Mostly done" or "80% complete" is NOT PASS.

---

### PARTIAL PASS

Core deliverable exists and is usable, but some items are incomplete or unverifiable.

**Common PARTIAL scenarios:**
- ✅ Core model and engineering drawing complete
- ⚠️ Section view not created (tool BLOCKED)
- ⚠️ GD&T not created (tool BLOCKED)
- ⚠️ Some verified manufacturing-relevant dimensions or GD&T coverage are missing, but the core deliverable remains inspectable
- ⚠️ Dimension layout not perfect but still readable
- ⚠️ Some fillets/chamfers missing (edge selection difficult)
- ⚠️ Some tolerance values text-only, not on dimension objects
- ⚠️ Strict layout verification failed but visual check passes

**PARTIAL is an acceptable outcome when:**
- Limitations are clearly documented
- Limitations are due to tool availability not poor execution
- Core manufacturing information is present
- User would not be misled about drawing usability

**PARTIAL is NOT acceptable when:**
- Core model broken
- Drawing corrupted
- Title block labels overwritten
- Source template modified
- Source code modified
- Report deliberately inflates status

---

### FAIL

Core deliverable broken, protection violated, or persistence verification failed.

**Common FAIL scenarios:**
- ❌ CATPart has multiple bodies, empty body, or failed features
- ❌ Save-close-reopen loses features or corrupts model
- ❌ Drawing loses views or corrupts on reopen
- ❌ Source template SHA256 changed during task
- ❌ Fixed uppercase labels in title block overwritten
- ❌ MCP source code modified during design task
- ❌ Only plain text for dimensions (no real dimension objects)
- ❌ PDF unreadable or blank
- ❌ STEP file invalid (no ISO-10303-21 signature)
- ❌ Multiple orphan sketches or failed features left in model
- ❌ Report makes claims clearly contradicted by evidence

---

### BLOCKED

Cannot safely proceed due to missing tools, unidentifiable fields, template issues, or environment problems.

**Common BLOCKED scenarios:**
- ❌ Required MCP tool does not exist (section view, GD&T, etc.)
- ❌ Cannot reliably identify title block value fields
- ❌ Cannot reliably identify technical notes text object
- ❌ Source template corrupted or has pre-existing user views
- ❌ CATIA connection fails and cannot be restored
- ❌ File permission prevents saving to output directory
- ❌ User provides contradictory requirements that cannot be resolved

**BLOCKED best practices:**
- Stop immediately, do not attempt workarounds
- Document exactly what is blocked and why
- Suggest what would unblock (new tool, user clarification, etc.)
- Do NOT forge ahead with substandard results
- Do NOT use COM scripts or source modification to unblock yourself

---

### NOT ATTEMPTED

Recognized as in-scope for the skill but not attempted in this particular task.

- Not PASS (wasn't done)
- Not FAIL (didn't try and break)
- Not BLOCKED (tool may exist, just not used)
- Separate status indicating scope cut short for time or priority reasons

---

## Status Aggregation Rules

**Single item failure can drag down whole status:**

| If any mandatory item is... | Then overall status cannot be better than... |
|-----------------------------|---------------------------------------------|
| FAIL | FAIL |
| BLOCKED | BLOCKED (or PARTIAL if core work done anyway) |
| PARTIAL | PARTIAL |
| VERIFIED | No downward drag |

**No averaging.** The worst status among mandatory items sets the ceiling.

Example:
- Model: VERIFIED
- Views: VERIFIED
- Dimensions: VERIFIED
- GD&T: BLOCKED
- **Overall ceiling = BLOCKED (or PARTIAL if GD&T nice-to-have only)**

---

## Mandatory vs Optional Items

### Always Mandatory
- Single solid body in CATPart
- No failed features / empty sketches
- CATPart persistence verification
- Template audit
- Single template copy creation
- Three views in same drawing
- Source template SHA256 protection
- No source code modification
- Fixed label protection
- CATDrawing persistence verification
- PDF export
- STEP export
- Honest status reporting

### Conditionally Mandatory (if required by spec)
- Section views
- GD&T / datums
- Specific dimension tolerances
- Material callouts
- Finish/coating callouts

### Optional / Nice-to-have
- Isometric view
- Detail views
- Cosmetic dimension arrangement
- Non-critical fillets and chamfers

---

## Evidence Hierarchy

For any claim, prefer stronger evidence over weaker.

### Strongest: Object verification
- Feature exists in feature tree
- Dimension enumerated via drawing API
- GD&T object enumerated
- Table cell readback matches request

### Strong: File verification
- File exists
- Size > 0
- SHA256 matches expected
- Valid ISO-10303-21 header for STEP
- PDF header indicates valid PDF

### Medium: Tool return value
- Tool returned ok = true
- Value readback from tool matches expected
- No warnings or errors in tool output

### Weakest: Visual verification from PDF
- "It looks ok in the PDF"
- Acceptable as secondary verification
- Acceptable fallback if tool verification is too strict
- NOT acceptable alone for critical claims without supporting evidence

---

## Persistence Verification Weight

**Save-close-reopen verification > all other verification**

Objects that do not survive save-close-reopen do not exist for manufacturing.
They might as well not have been created.

**Always require:**
- CATPart save → close → reopen → feature tree still good
- CATDrawing save → close → reopen → views/dimensions/values still good

**Before reopen:**
- You only know it works in current CATIA session memory
- CATIA sometimes loses things on save
- CATIA update on open sometimes behaves differently

**After reopen:**
- You know it will work for the next person
- You know the file on disk is valid
- This is the strongest form of evidence

---

## Status Consistency Check

Before finalizing report, cross-check for inconsistencies:

1. **Tool availability:**
   - If "GD&T tool does not exist" is stated...
   - ...then "GD&T complete" cannot also be true.
   - Inconsistency → FAIL on status consistency.

2. **Persistence:**
   - If "objects disappeared on reopen" is stated...
   - ...then "PASS" cannot also be true for those objects.

3. **Template protection:**
   - If "source template SHA changed" is stated...
   - ...then "PASS" cannot be true for template protection.

4. **Code modification:**
   - If "source code was modified" is true...
   - ...then overall cannot be PASS.

**Consistency error count:**
- Count every cross-check failure
- If any count > 0, overall cannot be PASS
- List all consistency errors in final report

---

## Final Report Must Include

For every status category:
- What was checked
- Evidence for the status assigned
- If PARTIAL: what exactly is incomplete and why
- If BLOCKED: exactly what tool or identification is missing and why

For summary table:
- Every category gets VERIFIED / PARTIAL / FAIL / BLOCKED status
- No empty statuses
- No "N/A" for mandatory items (if not applicable, explain why)

For overall status:
- Explicit overall status
- Justification based on single worst item
- If PARTIAL, state clearly what would be needed for PASS
- No vague language like "mostly complete"
