# CHANGELOG

## v1.0.0 - 2026-08-07

### Created
- Initial skill structure at `%USERPROFILE%\.agents\skills\catia-engineering-drawing`
- Main SKILL.md with frontmatter, purpose, non-negotiable rules, and status definitions
- Standard 20-phase execution workflow in references/workflow.md
- 3D modeling guidelines in references/modeling-guidelines.md
- Template drawing workflow emphasizing single-copy creation and view addition to existing drawing
- Dimension creation and layout best practices with authenticity requirements
- Tolerances and GD&T documentation with clear distinction between real objects and text-only
- Title block and technical notes procedures with strict fixed uppercase label protection
- Known failures catalog (KF-001 through KF-010) with symptoms, causes, and mitigations
- Quality rubric defining VERIFIED / PARTIAL / FAIL / BLOCKED criteria and status aggregation rules
- Case study: Flanged Shaft Support Block (production task used to create the skill)
- Post-task learning loop procedure with evidence gates for skill updates
- Smoke test (8 questions) for rapid skill validation after changes
- 13 evaluation cases covering full workflow range
- OpenAI agent configuration file

### Tool Capabilities Verified (from Case Study)
- CATPart creation with Pad features
- Circular Pocket (hole) creation
- Edge fillet creation
- Save → Close → Reopen persistence verification
- Template audit via `audit_drawing_template`
- Single template copy creation via `create_drawing_from_template`
- Three view generation via `catia_add_3view_to_existing_drawing`
- First angle projection layout verification
- Real linear dimension creation via `catia_add_linear_dimension`
- Technical notes text replacement via `set_drawing_text_items`
- Title block table cell updates
- PDF export via `catia_export_active_drawing`
- STEP export via `catia_export` with ISO-10303-21 verification
- Source template SHA256 integrity verification

### Tool Limitations Verified (from Case Study)
- GD&T / Feature Control Frame creation: BLOCKED, no tool
- Datum symbol creation: BLOCKED, no tool
- Section view creation: BLOCKED, no tool
- Chamfer creation: Tool verification incomplete, edge selection difficult
- Edge/Face topological selector stability: PARTIAL, names are not stable
- Dimension auto-arrange strict readback: PARTIAL, tolerance is very tight
- Pocket volume verification: PARTIAL, may produce false negatives in some cases

### Protection Rules Enforced
- No MCP source code modification during design tasks
- Source CATDrawing template SHA256 integrity check
- Fixed uppercase label protection in title blocks
- Single template copy creation (no recreation after views exist)
- Plain text cannot substitute for real dimensions or GD&T
- Save-close-reopen mandatory verification
- Honest status reporting, no PARTIAL → PASS inflation

### Source Case
- Production task: Flanged Shaft Support Block
- Output directory: D:\Catia-MCP-Test\flanged_shaft_support_block
- All task outputs verified created and valid
- No MCP source code modified
- No source template modified

### Skill Files Created
| File | Purpose |
|------|---------|
| SKILL.md | Main skill definition |
| CHANGELOG.md | This file |
| agents/openai.yaml | Agent interface config |
| references/workflow.md | 20-phase execution workflow |
| references/modeling-guidelines.md | 3D modeling best practices |
| references/template-drawing-workflow.md | Template drawing procedures |
| references/dimensions-and-layout.md | Dimension creation rules |
| references/tolerances-and-gdt.md | Tolerance and GD&T authenticity rules |
| references/title-block-and-technical-notes.md | Title block update procedures |
| references/known-failures.md | 10 known failure modes with mitigations |
| references/quality-rubric.md | Status definition and quality gates |
| references/learning-loop.md | Post-task continuous improvement process |
| references/case-study-flanged-shaft-support.md | Case study from initial creation task |
| evals/smoke-test.md | 8-question smoke test for skill changes |
| evals/eval-cases.md | 13 comprehensive evaluation cases |

### Total Files Created: 15
- Root: 2 files (SKILL.md, CHANGELOG.md)
- Agents: 1 file
- References: 9 files
- Evals: 2 files
# 2026-09-01 — Verified annotation and layout update

- Replaced obsolete “diameter/radius dimension unavailable” guidance with verified native contour-associated dimension workflow.
- Replaced obsolete “GD&T frame creation blocked” guidance with verified native DrawingGDT creation and HeadTarget attachment readback.
- Added static projected-contour materialisation requirements and disclosure of lost CATPart associativity.
- Added manual view-local dimension placement, boundary-box readback, per-view collision analysis, and Background View legend placement guidance.
- Clarified that FCF datum references do not prove independent datum-feature symbols exist.
