# Template Drawing Workflow

## Core Principles

1. **Source template is read-only** - Never modify it
2. **Work only on a copy** - Created exactly once
3. **All views go into the same copy** - No separate drawing files
4. **Verify projection from the template** - Never hardcode

---

## Phase: Template Audit

**Tool:** `audit_drawing_template`

**Purpose:** Verify template is clean and suitable before making any copy

**Audit must confirm:**
- Paper size (A0 expected for TAISHAN standard)
- Orientation (landscape expected)
- Projection method (First Angle expected)
- Non-system view count = 0
- Generative link count = 0
- Clean for reuse = true

**Record before proceeding:**
- Full template path
- File size before
- SHA256 hash before
- Last modified time

**Failure mode:**
- If template already has user views, BLOCKED
- If projection cannot be read, BLOCKED
- If audit itself fails, BLOCKED

---

## Phase: Create Target Template Copy

**Tool:** `create_drawing_from_template`

**Invocation count:** EXACTLY ONCE per target drawing

**Why only once:**
- Subsequent calls may erase views already added
- Subsequent calls may reset title block modifications
- Subsequent calls may erase dimensions already created

**Must verify after:**
- Target file exists at requested path
- Views count = 2 (Main View, Background View only)
- Paper size unchanged
- Projection method unchanged
- Template not recreated if drawing already has work

**Failure mode:**
- If this fails, do NOT retry with different parameters
- Do NOT fall back to `catia_new_part` style blank drawing
- Report BLOCKED and investigate template issue

---

## Phase: Add Three Views to Existing Drawing

**Tool:** `catia_add_3view_to_existing_drawing`

**Purpose:** Add Front / Top / Right views to the SAME template copy

**Why this tool only:**
- Older tools like `catia_create_3view_drawing_from_file` create a NEW blank drawing
- That would lose the template border, title block, etc.
- We want template + views in one file

**Precondition:**
- Target CATDrawing exists
- Exactly 2 views exist before (Main + Background)
- No user views yet added

**Must verify after:**
- Views count before = 2
- Views count after = 5
- Views added count = 3
- Front view exists and is generative
- Top view exists and is generative
- Right view exists and is generative
- All views have geometry_nonempty = true
- Drawing NOT recreated (would erase template)
- Template sanitization NOT called (would clean)
- Sheet settings NOT mutated (would change paper)

**Projection layout verification:**
- Top view BELOW Front view (First Angle projection)
- Right view LEFT of Front view (First Angle projection)
- Views do not overlap excessively
- Views fit within sheet margin

**Failure mode:**
- If wrong number of views, inspect carefully
- If views not generative, PARTIAL status
- If geometry empty, investigate model issue
- If views in wrong drawing file, FAIL

---

## Phase: Additional View Creation

**Section Views:**
- Current status: BLOCKED (no MCP tool)
- If tool becomes available, verify:
  - Cutting line position correct
  - Section view appears in expected location
  - Section geometry nonempty
  - Remains in same CATDrawing

**Isometric Views:**
- Current status: NOT ATTEMPTED
- Evaluate tool availability first
- Verify orientation matches design intent

**Detail Views:**
- Current status: NOT ATTEMPTED
- Evaluate tool availability first

---

## Phase: Post-View-Creation Checks

**Verify template integrity still intact:**
- Border still present
- Logo still present
- Title block still present
- Fixed uppercase labels unchanged
- Pre-populated tech notes from template still present (before modification)

**Verify drawing file still opens:**
- Save and reopen at this stage
- Confirm all views survived
- Confirm template elements survived

**Do NOT do:**
- Do NOT run template sanitization after views added
- Do NOT run create_drawing_from_template again
- Do NOT open old tools that create new drawings
