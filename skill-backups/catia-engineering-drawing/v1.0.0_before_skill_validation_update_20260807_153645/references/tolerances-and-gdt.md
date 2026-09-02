# Tolerances and Geometric Dimensioning & Tolerancing

## Critical Distinction

**Having tolerance text in the technical notes is NOT the same as having real GD&T objects on the drawing.**

| Item | Real object required? | Plain text acceptable? |
|------|----------------------|-----------------------|
| Dimension tolerance value | YES | NO |
| Limit deviation values | YES | NO |
| Fit designation (H7, h6, etc.) | Preferred | Text may be acceptable in some contexts |
| Datum symbol | YES | NO |
| Feature Control Frame | YES | NO |
| Surface finish symbol | YES | NO |
| General tolerance block | Usually table object | Technical notes area OK |

---

## Dimension Tolerance Types

### 1. General tolerance note (technical notes area)
```
General tolerances ISO 2768-m
Unless otherwise specified
```
**Status:** OK as text in technical requirements area

### 2. Dimension-specific tolerance
Example: `16 ±0.10`

**Must be:**
- Actual tolerance on the dimension object
- Not free text next to dimension
- Visible when dimension is selected

**Verification:**
- Inspect dimension object properties
- Save-close-reopen and verify tolerance survives

**If tool unavailable:**
- Mark PARTIAL
- Note that tolerance is stated in text but not on the dimension object

### 3. Limit deviations
Example: `25 +0.021 / 0` for H7 fit

**Must be:**
- Actual limit deviation values on dimension object
- Not manually typed text

**If tool unavailable:**
- Mark PARTIAL
- May still state intended fit in technical notes

---

## Datum Symbols

**Datum A, B, C identification:**
- Real datum triangle symbol attached to feature
- Letter inside square box
- Leader line pointing to datum feature

**Typical datum scheme for machined parts:**
- Datum A: Primary mounting face (largest flat surface)
- Datum B: Secondary alignment feature (center plane or axis)
- Datum C: Tertiary alignment feature (perpendicular center plane)

**Current status:**
- MCP tool: BLOCKED (no datum creation tool)
- Cannot create real datum symbols
- Must mark PARTIAL or BLOCKED if datums required

---

## Geometric Tolerances (GD&T)

### Feature Control Frame Structure
```
[Characteristic Symbol] | [Tolerance Value] | [Datum References]
```

### Common characteristics and their symbols
| Type | Symbol |
|------|--------|
| Position | ⌖ (position symbol) |
| Perpendicularity | ⟂ (perpendicularity symbol) |
| Parallelism | ∥ (parallelism symbol) |
| Flatness | □ (flatness symbol, actually parallelogram) |
| Circularity | ○ (circle symbol) |
| Cylindricity | ⌀ (diameter symbol with two parallel lines) |
| Concentricity | ◎ (concentricity symbol) |
| Symmetry | ⌯ (symmetry symbol) |
| Circular Runout | ↗ (arrow in circle symbol) |
| Total Runout | ↗↗ (double arrow) |

### Material Condition Modifiers
- Ⓜ Maximum Material Condition
- Ⓛ Least Material Condition
- Ⓡ Regardless of Feature Size

### Current status
- MCP tool: BLOCKED (no GD&T frame creation tool)
- Cannot create real Feature Control Frame objects
- Plain text imitation is NOT acceptable for manufacturing
- Must mark PARTIAL or BLOCKED if GD&T required

---

## Surface Finish / Roughness

### Standard symbols
- Ra value with removal: standard roughness symbol with tick
- Ra value without removal: circle on roughness symbol
- Any other surface treatment specification

### Current status
- MCP tool: UNKNOWN / NOT ATTEMPTED
- Verify tool availability before claiming capability
- If unavailable, mark PARTIAL

---

## Chamfer and Thread Notes

### Chamfer callout
`1 × 45°` style
- May be leader-attached dimension OR text note
- Prefer dimension object if available

### Thread callout
`M8 × 1.25 6H` style
- Typically text note with leader
- Verify tool supports thread annotations

---

## Reporting Requirements

### What must be explicitly stated in final report:
1. **Exactly which tolerances were created as real objects**
2. **Which datums exist as real datum symbols**
3. **Which GD&T frames exist as real Feature Control Frames**
4. **Which items are only present as text notes**
5. **Which required items are completely missing**

### What must NOT be done:
- Do NOT claim "GD&T complete" if only text exists
- Do NOT claim "datums established" if no datum symbols
- Do NOT use "technical notes mention tolerances" as proof of dimension tolerance
- Do NOT inflate PARTIAL to PASS because you mentioned it in text

### Acceptable PARTIAL scenario:
```
✓ Central hole dimension: Ø25 (real DrawingDimension object)
⚠️ H7 fit: stated in technical notes, no real tolerance object
⚠️ Datum A: text description only, no real datum symbol
⚠️ Position tolerance: text description only, no real FCF
```

### BLOCKED scenario:
```
❌ GD&T: MCP tool does not expose Feature Control Frame creation
❌ Datum symbols: MCP tool does not expose datum symbol creation
Task cannot complete required GD&T with available tools
```

---

## Persistence Verification

**All tolerance/GD&T objects must survive save-close-reopen:**
1. Create all tolerances and GD&T
2. Save CATDrawing
3. Close CATDrawing
4. Reopen CATDrawing
5. Re-enumerate and verify each tolerance/GD&T object still exists
6. Verify properties unchanged

**Why verify:**
- Some objects may not save correctly in certain CATIA versions
- Associativity may break on save
- Objects in certain views may have persistence issues

**If objects disappear on reopen:**
- Mark FAIL for that tolerance/GD&T item
- Document the regression
- Do NOT claim PASS based on before-save state only
