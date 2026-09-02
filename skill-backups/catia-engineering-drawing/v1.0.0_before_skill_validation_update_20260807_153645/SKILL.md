---
name: catia-engineering-drawing
description: Use for any CATIA V5 MCP task involving mechanical part modeling, template-based CATDrawing creation, three-view or section-view generation, manufacturing dimensions, tolerances, GD&T, technical requirements, title-block value fields, persistence checks, PDF/STEP export, or repair and continuation of an existing CATIA engineering drawing. Do not use for MCP source-code repair or unrelated programming tasks.
---

# CATIA Engineering Drawing Skill

## Purpose

Codex Skill for executing CATIA V5 mechanical part modeling and engineering drawing production through the MCP server interface. This skill standardizes workflows, prevents common errors, enforces evidence-based status reporting, and protects source code and templates from accidental modification.

## When to use

- Starting a new 3D mechanical part modeling task in CATIA V5
- Creating or completing a template-based engineering drawing (CATDrawing)
- Adding views, dimensions, tolerances, or GD&T to an existing CATDrawing
- Updating title block fields and technical requirements
- Performing save-close-reopen persistence verification
- Exporting PDF/STEP deliverables
- Reviewing or continuing an incomplete CATIA design task
- Reporting accurate task status with evidence

## When not to use

- MCP server source code debugging or repair
- Python programming tasks unrelated to design execution
- General file manipulation not involving CATIA MCP
- Tasks explicitly requesting source code modification

## Required references

- `references/workflow.md` - Standard execution phases
- `references/modeling-guidelines.md` - 3D modeling best practices
- `references/template-drawing-workflow.md` - Template drawing procedures
- `references/dimensions-and-layout.md` - Dimension creation and layout rules
- `references/tolerances-and-gdt.md` - Tolerances and geometric dimensioning
- `references/title-block-and-technical-notes.md` - Title block and technical notes
- `references/known-failures.md` - Known issues and mitigations
- `references/quality-rubric.md` - PASS/PARTIAL/FAIL/BLOCKED criteria
- `references/learning-loop.md` - Post-task improvement process

## Non-negotiable rules

1. **All CATIA design operations must use only existing MCP tools.**
2. **Design tasks must not modify MCP, Python, or project source code.**
3. **Audit the drawing template BEFORE creating the target template copy.**
4. **Invoke `create_drawing_from_template` EXACTLY ONCE per target CATDrawing.**
5. **Three views must be added using `catia_add_3view_to_existing_drawing` to the SAME template copy.**
6. **Do NOT use older view-generation tools that may create a blank Drawing.**
7. **Projection method must be READ from the actual template; never hardcode without evidence.**
8. **Dimensions MUST be real linked dimension objects. Plain DrawingText is NOT a substitute.**
9. **GD&T MUST be real datum symbols or Feature Control Frames. Plain text is NOT a substitute.**
10. **Replace technical requirements ONLY in the target CATDrawing copy. NEVER modify the source template.**
11. **Title block updates MUST modify named VALUE fields ONLY. NEVER overwrite fixed uppercase labels.**
12. **Critical writes require readback verification before declaring success.**
13. **CATPart and CATDrawing MUST be saved, closed, and reopened BEFORE final acceptance.**
14. **PDF export MUST undergo readability and layout inspection.**
15. **Source template SHA256 MUST be identical before and after the task.**
16. **When mandatory items are missing or unverifiable, status MUST be PARTIAL, FAIL, or BLOCKED. Never inflate to PASS.**

## Standard execution phases

| Phase | Description | Critical check |
|-------|-------------|----------------|
| 1 | Parse design requirements | Distinguish explicit vs assumed vs missing |
| 2 | Output MCP tool execution plan | List intended tools and sequence |
| 3 | Create robust CATPart features | Single valid solid, no empty sketches |
| 4 | Model quality inspection | Update check, volume, bounding box |
| 5 | CATPart persistence verification | Save → Close → Reopen → Inspect |
| 6 | Source template audit | Paper size, orientation, projection, clean |
| 7 | Create target template copy | `create_drawing_from_template` ONCE |
| 8 | Add three views to existing drawing | Same CATDrawing, verify generative state |
| 9 | Create section / auxiliary views if supported | Verify geometry nonempty |
| 10 | Create manufacturing dimensions | Real dimension objects only |
| 11 | Create tolerances, datums, and GD&T | Real objects only |
| 12 | Replace technical requirements in target drawing | Source template untouched |
| 13 | Update title block named value fields | Fixed uppercase labels protected |
| 14 | Dimension layout analysis and optimization | No overlaps, no title-block coverage |
| 15 | CATDrawing persistence verification | Save → Close → Reopen → Full inspection |
| 16 | Export PDF | Visual readability confirmation |
| 17 | Export STEP | ISO-10303-21 signature verification |
| 18 | Source template protection verification | SHA256 unchanged |
| 19 | Evidence-based status report | No inflated claims |
| 20 | Run post-task learning loop | Document lessons, improve skill if applicable |

## Evidence and status rules

### VERIFIED
- Has object-level, file-level, or visual evidence
- Successfully completed save-close-reopen cycle
- Readback matches requested value

### PARTIALLY VERIFIED
- Core deliverable exists but incomplete
- Some mandatory items missing or unverifiable
- Example: Model and views exist, but GD&T unavailable

### FAILED
- Core deliverable broken or missing
- Persistence test failed
- Source template modified
- Source code modified

### BLOCKED
- Required tool unavailable
- Required field cannot be reliably identified
- Template corrupted or missing
- Cannot safely proceed without user input

### NOT ATTEMPTED
- Recognized as in-scope but not executed
- Not counted as PASS or FAIL

### NO EVIDENCE
- No file, object, or visual proof exists
- Must not be claimed as verified

## Post-task learning loop

After EVERY task using this skill, regardless of outcome:

1. Compare user requirements against actual completion
2. Document successes, failures, rollbacks, and supporting evidence
3. Separate one-time parameters from generalizable experience
4. Write new experience into the task report first, not directly into the skill
5. Update the formal skill ONLY when the experience is reproducible with regression evidence
6. NEVER modify the skill mid-task
7. NEVER use skill rules to paper over MCP source-code defects
8. Always backup the skill before updating
9. Always run the smoke test after skill updates
10. When no new generalizable experience exists, explicitly record `NO_SKILL_UPDATE_REQUIRED`
