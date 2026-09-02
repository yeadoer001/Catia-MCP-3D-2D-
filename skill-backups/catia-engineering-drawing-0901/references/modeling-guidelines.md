# 3D Modeling Guidelines

## General Principles

- Model one feature at a time
- Verify after each feature
- Fix problems before stacking more features
- Prefer simple sketches and fewer complex operations
- Avoid sketches that depend on generated geometry where possible

## Base Feature Creation

### Rectangular base pad
```
1. Create sketch on origin plane (XY recommended)
2. Draw centered rectangle (origin at center)
3. Pad symmetrically for even thickness
4. Verify volume increases as expected
```

### Circular boss on top
```
1. Create sketch on base top surface or offset plane
2. Draw circle centered on origin
3. Pad upward (not symmetric)
4. Verify boss fuses with base (single solid)
```

### Holes through entire part
```
1. Prefer through-all limit type if supported
2. If through-all not working, use dimension > total part height
3. Verify volume decreases as expected
4. If volume unchanged, investigate direction, sketch plane, or dimension
5. DO NOT assume success simply because no error returned
```

## Hole Pattern Strategy

### 4-hole rectangular pattern
```
1. Positions: (±X, ±Y)
2. Always create first hole and verify it cuts material
3. Create remaining 3 holes individually if pattern tool unavailable
4. Verify each hole removes material
5. If volume verification fails but feature exists, note as PARTIAL
```

## Fillets and Chamfers

### Edge selection difficulty
- CATIA topological boundary names are not stable
- Edge selectors like `edge:1` depend on selection order
- Some features (fillets themselves) create new edges and change numbering

### Best practices
1. Create fillets early when edge count is low
2. Verify fillet removes expected sharp edges
3. Check for unexpected geometry changes
4. If edge cannot be reliably selected, skip and document as PARTIAL

### Chamfer tool availability
- Current MCP may not expose chamfer creation tool
- If tool unavailable, mark as PARTIAL
- Do NOT fake chamfer with multiple cuts
- Do NOT hide missing chamfer in report

## Feature Naming Convention

Recommended feature names (for consistency, not required):
- `BasePad` - Main rectangular base
- `BaseCornerFillet` - Rounded corners on base
- `CenterBoss` - Raised circular feature
- `CenterBore` - Central through-hole
- `MountingHole` / `MountingHole1`, `MountingHole2`, etc.
- `BossRootFillet` - Fillet at base of raised feature
- `BoreChamfer` - Entrance chamfer on bore

## Single Solid Rule

**The final CATPart must contain exactly one valid solid body.**

Verification method:
1. No empty Body objects
2. No separate surface bodies intended as solid
3. Volume > 0 after all operations
4. Update succeeds without errors

## Empty Sketch Rule

**Do not leave empty sketches in the feature tree.**

- If you create a sketch then abandon it, delete it
- If the tool leaves orphan sketches after rollback, clean them up
- Count sketches before and after to detect orphans

## Failed Feature Rule

**No failed features allowed in final feature tree.**

- If a feature fails and rolls back, verify it actually disappears
- If a failed feature remains, CATIA update will fail downstream
- Delete failed features before continuing
- If you cannot delete them, start over with a new part

## Update Verification

**Run `catia_update_active_part` before save:**
- Must complete without errors
- Volume reading must succeed
- Feature tree must remain stable

## Symmetry and Origin

- Base feature should be centered at origin for symmetrical parts
- Holes should be symmetric where intended
- Use symmetry to reduce dimensioning complexity in drawing

## Dimensioning Strategy for Modeling

- Prefer dimensions that will also appear in drawing
- Use standard hole sizes where applicable
- Use standard fillets where applicable
- Document all non-standard dimensions clearly in report
