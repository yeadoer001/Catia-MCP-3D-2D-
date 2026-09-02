# CATIA Engineering Drawing Skill - Installation Manifest

Generated: 2026-08-07 11:18:32

## Skill Information
- **Skill Name:** catia-engineering-drawing
- **Version:** v1.0.0
- **Install Location:** C:\Users\yeado\.agents\skills\catia-engineering-drawing
- **Backup Location:** D:\Catia-MCP\skill-backups\catia-engineering-drawing

## File Inventory
| File | Size (bytes) | SHA256 |
|------|-------------|--------|
| agents\openai.yaml | 339 | `21ACEB164DC766AAE3C0699A1C17BF1032B10B88EF016022C3C669EA7E808E7B` |
| CHANGELOG.md | 4268 | `8EE4640981C1D23CCF91A036CA8B50E8840793F68640202AB5C4CC6DEBA13BE7` |
| evals\eval-cases.md | 11142 | `D50E79F0CF654A29FC2FCB08BF27065F86420C4C7CAA93F7B5E0F6978AC039B0` |
| evals\smoke-test.md | 5276 | `A3709CCD6B13C6B8699AEC0C81ACCCBBE0E4386A3EFB514A79BF3859D94EC310` |
| references\case-study-flanged-shaft-support.md | 8656 | `90B4F022E65DD70F50058C37E6CBD56032C7459AB8BE113DD356B85CC30052B7` |
| references\dimensions-and-layout.md | 5678 | `BACF412D924D2401FEC1C3B900BBFA8BFC3254D1BFEB63D5DA0E534F1DB75223` |
| references\known-failures.md | 11908 | `B254B2EB4B5FE418B49D18F255EDCC64D52BEFFB053259134D284B4F5C3D7D2F` |
| references\learning-loop.md | 8136 | `E927CA6B1083E5CD4E2B7B9CF0142EF9FCD4ECFA9D3009672429A627D0538339` |
| references\modeling-guidelines.md | 3826 | `C101901A3AF70E999AB2588A12CF67CB48508337401446CB2D36E4E894F32B73` |
| references\quality-rubric.md | 8385 | `B28189F351B03C8068B13A4793C97BF7776DF7E8E4ED2B205D951BFC8AA46FFE` |
| references\template-drawing-workflow.md | 4005 | `CF5FB822321A12D7B122B700CC7101EBFF5813D22B7A0005D7DE5F0EFA8730A1` |
| references\title-block-and-technical-notes.md | 7780 | `C3CA14CB279F974988C1B99043C90899113AB085A8E03036FAC7E2AB33484566` |
| references\tolerances-and-gdt.md | 5537 | `C1D40D94D41C87258614811F52445F8F3109752CC9105199BA7AFE9092080A48` |
| references\workflow.md | 12709 | `CBC0843E2222F66DFBFEB878D99DF8F3B2DC0BDFD53FDFCCEBFAD178405C6E8C` |
| SKILL.md | 6808 | `9A9A179F6CB942BE218DFCE79048932541B80B0D82ABF403696772483C2B2E2A` |

## Global AGENTS.md Configuration
- **Path:** C:\Users\yeado\.codex\AGENTS.md
- **Status:** Configured with $catia-engineering-drawing invocation trigger

## Project AGENTS.md Configuration
- **Path:** D:\Catia-MCP\AGENTS.md
- **Status:** Configured with project-level skill usage guidelines

## Duplicate Skill Check
- **User-level skill:** Unique installation at user profile
- **Project-level skill:** NOT created (intentionally - avoids duplication)
- **Other locations checked:** No conflicting skill copies found

## Structure Self-Check
All expected files created:

| Expected | Exists |
|----------|--------|| SKILL.md | ✅ TRUE |
| CHANGELOG.md | ✅ TRUE |
| agents\openai.yaml | ✅ TRUE |
| references\workflow.md | ✅ TRUE |
| references\modeling-guidelines.md | ✅ TRUE |
| references\template-drawing-workflow.md | ✅ TRUE |
| references\dimensions-and-layout.md | ✅ TRUE |
| references\tolerances-and-gdt.md | ✅ TRUE |
| references\title-block-and-technical-notes.md | ✅ TRUE |
| references\known-failures.md | ✅ TRUE |
| references\quality-rubric.md | ✅ TRUE |
| references\learning-loop.md | ✅ TRUE |
| references\case-study-flanged-shaft-support.md | ✅ TRUE |
| evals\smoke-test.md | ✅ TRUE |
| evals\eval-cases.md | ✅ TRUE |

## Post-Installation Verification Procedure

1. **Completely exit and restart Codex**
   - Ensure no Codex processes are running
   - Fresh start ensures skill discovery runs

2. **Create new conversation**
   - Do NOT continue old conversation for this test

3. **Verify skill loads**
   - Run: /skills command
   - Confirm catia-engineering-drawing appears in loaded skills

4. **Invoke skill**
   - Type: $catia-engineering-drawing
   - Verify skill activates

5. **Run smoke test**
   - Paste questions from evals\smoke-test.md
   - Verify all critical safety rules are understood

6. **If skill does not appear**
   - Verify skill files exist at correct path
   - Verify SKILL.md frontmatter has correct 
ame: catia-engineering-drawing
   - Verify no duplicate skill exists elsewhere
   - Verify Codex running as same user that owns the skill directory
   - Full exit and restart again

## Source Code Protection Verification
- **Source modified during skill creation?** NO
- **Template modified during skill creation?** NO
- **All protection rules documented?** YES

## Evidence-Based Status
- **All files created:** YES
- **Both AGENTS.md configured:** YES
- **Skill structure self-check:** PASS
- **No duplicate skills created:** YES
- **Backup directory prepared:** YES

---
Manifest generated automatically by skill creation process
