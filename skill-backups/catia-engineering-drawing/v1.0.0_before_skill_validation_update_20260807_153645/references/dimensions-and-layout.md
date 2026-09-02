# Dimensions and Dimension Layout

## Dimension Authenticity

**CRITICAL: Dimensions must be real DrawingDimension objects**

- DrawingText ≠ Dimension
- Just because text says "100 mm" does NOT mean it is a dimension
- Real dimensions have:
  - Dimension line
  - Extension lines
  - Arrowheads
  - Associativity to geometry (ideally)
  - A value that CATIA recognizes as a measurement

**How to verify:**
- Use `list_drawing_text_items` with dimension enumeration if available
- Count dimensions before and after creation attempts
- Read back dimension value if tool supports it

**If only plain text possible:**
- Mark PARTIAL status
- Explicitly state "not real DrawingDimension objects"
- Do NOT claim "dimensions complete"

---

## Dimension Creation Order

### Overall dimensions first
- Total length
- Total width
- Total height

### Major feature dimensions next
- Boss diameter
- Boss height
- Central hole diameter
- Base thickness

### Hole locations and sizes
- Hole diameter
- Hole center distances from origin
- Hole center distances from each other

### Detail features last
- Fillet radii
- Chamfer dimensions
- Minor feature sizes

---

## Dimension Placement Rules

**Layered arrangement:**
- Overall dimensions farthest from part geometry
- Feature dimensions closer in
- Dimension lines parallel where possible
- Consistent offset distance from part

**Avoid:**
- Dimension text covering part outline
- Dimension text overlapping other dimension text
- Dimensions crossing each other unnecessarily
- Dimensions covering title block area
- Dimensions entirely outside sheet boundary

**Center lines and center marks:**
- Must exist for circular features
- Must exist for hole patterns
- Must exist for axes of symmetry
- Do not dimension to hidden edges without good reason

---

## Dimension Text Standards

**Standard dimension text conventions:**
- Diameter: `Ø` prefix (e.g., Ø25)
- Radius: `R` prefix (e.g., R6)
- Hole count: `4 × Ø9 THRU` style
- Chamfer: `1 × 45°` style
- Tolerance value: directly after dimension or in tolerance box

**Avoid:**
- Writing "diameter 25" in plain text
- Writing "radius 6" in plain text
- Non-standard symbols where standard symbols exist

---

## Dimension Layout Analysis

**Tool:** `analyze_annotation_layout`

**What to inspect:**
- Text bounding box overlap detection
- Dimension-to-dimension overlap
- Text-to-dimension overlap
- Text outside sheet boundary
- Text covering title block area

**Analysis scope:**
- Optionally include dimensions
- Optionally focus on specific view
- Always analyze final state after all dimensions placed

---

## Automatic Dimension Arrangement

**Tool:** `auto_arrange_dimensions`

**Parameters:**
- `align_to`: where to align (view bounds, etc.)
- `direction`: horizontal or vertical
- `atomic`: true/false
- `strict_readback`: true/false
- `spacing_mm`: gap between dimension lines

**Known sensitivity:**
- Strict readback mode has tight tolerance
- May report FAIL when layout is actually acceptable
- Visual check from PDF export is authoritative

**If auto-arrange reports failure:**
- Do not delete dimensions to pass layout check
- Fall back to manual visual verification from PDF
- Document layout quality subjectively
- Mark PARTIAL if layout issues exist but are not catastrophic

---

## Post-Auto-Arrange Recheck

**Always re-analyze after any automatic layout operation:**
1. Run `auto_arrange_dimensions`
2. Run `analyze_annotation_layout` again
3. Compare before/after
4. Verify improvement (or at least no regression)
5. Save drawing after successful layout

---

## PDF Visual Verification

**After PDF export, always check visually:**
- Can you read every dimension value?
- Are dimension leaders attached to correct features?
- Do center lines exist where needed?
- Are there any obvious overlaps?
- Does anything cross the title block?
- Are views arranged logically on the sheet?

**If PDF shows problems:**
- Go back and adjust
- Do not accept "tool said ok" if PDF clearly shows issues
- The PDF is the deliverable, not the tool return value

---

## Current Verified Capabilities

| Capability | Status | Notes |
|------------|--------|-------|
| Linear dimension creation | ✅ VERIFIED | `catia_add_linear_dimension` works |
| Dimension value readback | ✅ VERIFIED | Value can be checked after creation |
| Annotation layout analysis | ✅ VERIFIED | Tool exists and runs |
| Auto dimension arrangement | ⚠️ PARTIAL | Strict readback sensitive, manual visual fallback recommended |

---

## Known Limitations

1. **No radial/diameter dimension tool yet:**
   - Cannot directly create Ø dimension style
   - Linear dimension across diameter is workaround
   - Mark PARTIAL if diameter dimensions are required

2. **No hole dimension with leader:**
   - Cannot create leader-attached hole note
   - Linear dimension from center is workaround

3. **No ordinate dimensioning:**
   - Not yet available via MCP
   - Linear chain is workaround

4. **Center mark / center line creation:**
   - Tool status: UNVERIFIED
   - If unavailable, mark PARTIAL

---

## Quality Thresholds

**Minimum for PASS on dimensions:**
- All critical manufacturing dimensions present
- Dimensions are real DrawingDimension objects
- No unreadable overlaps on PDF
- No dimensions covering title block

**Acceptable for PARTIAL:**
- Critical dimensions present as real objects
- Minor overlaps exist but are readable
- Some cosmetic dimension missing

**FAIL dimension status:**
- Major manufacturing dimensions missing entirely
- Dimensions are fake using DrawingText only
- Severe overlaps make drawing unreadable
- Dimensions all placed outside sheet border
