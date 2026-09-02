# Post-Task Learning Loop

Every task using this skill must complete the learning loop before finalizing.
The loop ensures we improve systematically without corrupting the skill with unproven changes.

---

## Step 1: Full Task Debrief

Compare user requirements against actual completion:

| Requirement | Attempted? | Actual Status | Evidence | Gap / Issue |
|-------------|------------|---------------|----------|-------------|
| Req 1 | Yes/No | VERIFIED/PARTIAL/FAIL/BLOCKED | file path, feature count, etc. | describe gap |
| Req 2 | ... | ... | ... | ... |

**Must distinguish:**
- What the user explicitly asked for
- What we assumed without asking
- What we chose not to do for tool limitations

---

## Step 2: Success / Failure Inventory

### Document All Successes
Which steps went perfectly?
- Tool calls worked as expected
- Verification passed cleanly
- No unexpected issues

### Document All Failures
Which steps failed or had problems?
- Tool returned error
- Verification failed despite tool success
- Objects disappeared on reopen
- Layout issues
- Identification issues

### Document All Rollbacks
Which attempts were rolled back?
- Why did rollback become necessary
- What was the original attempt
- Did rollback succeed cleanly
- Any residual artifacts after rollback

### Document All Evidence
Every claim needs supporting evidence:
- File paths
- File sizes
- SHA256 values
- Tool outputs
- Before/after measurements

---

## Step 3: Generalizable vs Case-Specific Separation

### Generalizable Experience
Applies to ALL or MANY future CATIA tasks:
- "Pocket volume verification sometimes gives false negatives"
- "Strict dimension layout readback is too sensitive"
- "Edge selection for fillets is unreliable after many features"
- "Fixed uppercase labels must be protected during title block update"

**If generalizable:**
- Candidate for skill update after validation
- Must NOT update skill immediately after this task
- Must go through validation step first

### Case-Specific Experience
Applies ONLY to this particular part or this task:
- "This part is 100 × 70 × 30 mm"
- "The center hole was Ø25 H7"
- "item_id S1/V2/TEXT/47 was the technical notes field"
- "Mounting holes were at (±35, ±22)"

**If case-specific ONLY:**
- DO NOT update skill rules
- DO NOT hardcode dimensions into workflow
- DO NOT hardcode item_ids into skill
- Document in case study only

---

## Step 4: Evidence Quality Gate for Skill Updates

**Before updating the skill with new learning, ALL must be true:**

1. ✅ The observation occurred in at least one complete task
2. ✅ The observation is confirmed by objective evidence (tool output, file change, etc.)
3. ✅ The observation is NOT just a one-time fluke with obvious other cause
4. ✅ The mitigation is known and has been successfully applied at least once
5. ✅ The mitigation does not break other known working patterns
6. ✅ The proposed skill rule change is clear and actionable
7. ✅ Smoke test passes after the change
8. ✅ The change does not remove existing useful guidance
9. ✅ You are not just papering over an MCP source code bug
10. ✅ There is no simpler existing rule that already covers it

**If any of these fail:**
- Do NOT update the formal skill yet
- Document the observation in the case study only
- Mark it as "candidate learning"
- Validate in next similar task first

---

## Step 5: When to Actually Update the Skill

**Safe times to update:**
- After at least one full task validates the learning
- Between tasks, never mid-task
- When the current task is fully complete and saved
- After smoke test of the proposed change

**UNSAFE times to update:**
- ❌ In the middle of executing a design task
- ❌ While CATIA documents are still open
- ❌ Right after a failure, before understanding it
- ❌ To make a current task status look better
- ❌ To work around an MCP source bug

**Update procedure:**
1. Backup entire current skill directory
2. Apply proposed changes
3. Run smoke test (see evals/smoke-test.md)
4. Verify no regressions in existing rules
5. Update CHANGELOG.md
6. Document version number change

---

## Step 6: Handling MCP Source Defects

**If the root cause is a bug in MCP source code:**

1. ❌ Do NOT modify source code during design task
2. ❌ Do NOT update skill rules to pretend the bug doesn't exist
3. ❌ Do NOT update skill to "accept" the broken behavior as normal
4. ✅ Document the bug clearly in the task report
5. ✅ Mark appropriate items BLOCKED or PARTIAL due to tool defect
6. ✅ File a separate bug report outside the design task
7. ✅ Only after source is fixed AND verified, update skill accordingly

**Important principle:**
The skill documents how to work with the CURRENT tools, not how we wish the tools worked.
If tools are broken, the skill reflects that reality honestly.
It does not rewrite reality to make the tools look better.

---

## Step 7: No-Update Scenario

**When to explicitly record "NO SKILL UPDATE REQUIRED":**

- All observations are case-specific only
- All issues were one-time user errors
- All successes already covered by existing skill rules
- No gaps found in existing workflow
- The task followed the skill perfectly without incident

This is still a valid outcome of the learning loop.
The loop should run every time, but it doesn't have to produce changes every time.

---

## Step 8: Case Study Documentation

**If this task produced notable learning, update the appropriate case study:**
- What worked well
- What went wrong
- What was surprising
- What tools behaved unexpectedly
- What mitigations worked
- What mitigations failed
- How long things actually took vs expected
- Where skill could improve but doesn't yet

**Case study files are NOT part of the core skill rules:**
- They live separately in references/
- Clearly marked CASE STUDY ONLY
- May contain specific dimensions and item_ids for reference
- Do not get treated as default workflow rules

---

## Learning Loop Anti-Patterns to Avoid

### 1. "Every task must change the skill"
False. Some tasks just confirm existing skill works well. No change needed.

### 2. "Update immediately after observing something"
False. Must go through evidence gate and validation first. Unproven observations stay in case study only.

### 3. "Make it say PASS"
Skill rules should NEVER be changed just to make a current task status look better.
Status reflects reality, not desired outcome.

### 4. "Hidden Workarounds"
If you had to do something weird and undocumented to make it work, that gap must be documented.
The skill must eventually be updated to either:
- Recommend the workaround if valid
- OR mark BLOCKED if workaround is not generally applicable

### 5. "One Data Point = Proven Pattern"
One observation is a hypothesis, not a proven rule.
Need at least one confirmation in separate task before rule change.

---

## Skill Hygiene

**The skill quality depends on not polluting it:**

- Prefer FEWER, STRONGER rules over many weak rules
- Each rule must have evidence behind it
- Each rule must be actionable
- Each rule must prevent a known failure mode
- Remove rules that are never relevant or always ignored
- Keep case study material separate from rule material
- Keep specific part dimensions out of core workflow
- Keep historical item_ids out of core workflow

**Good rule:** "Always verify save-close-reopen for both CATPart and CATDrawing."
**Bad rule:** "In the flanged shaft support, item_id S1/V2/TEXT/47 was technical notes."

---

## Continuous Improvement Mindset

The learning loop serves TWO masters:
1. **Completeness:** Did we do everything the user asked for?
2. **Process quality:** Did we follow the process correctly and learn what we should have?

Both matter. A task that produces the correct part but learns nothing is a missed opportunity.
A task that teaches us something important, even if PARTIAL status, is still valuable long-term.

Always be asking:
- "What did I learn that would help next time?"
- "Is this generalizable or just this part?"
- "What would I do differently next time?"
- "Does the skill need to change to capture that?"
