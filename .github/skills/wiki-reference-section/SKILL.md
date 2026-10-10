---
name: wiki-reference-section
description: "Create or fix a reference section for wiki pages by consolidating existing links into a proper reference-style block at the end of the page."
argument-hint: "[page or section to update]"
---

# Wiki Reference Section

Create or update the `References` section for this documentation-only wiki. Follow the project guidance in [copilot-instructions.md](../../copilot-instructions.md).

## Workflow

1. Identify the target page and locate all existing inline links that are relevant to the content.
2. Preserve the original technical meaning, intent, and source context; do not invent new references or facts.
3. If the page already has a `References` section, do not add a second one; instead, add or update the missing reference entries and replace any relevant inline links in the prose with the matching reference label.
4. When adding a reference entry, fetch the target URL content if needed to confirm the title and write a concise, accurate description; use the page's existing wording and context to keep the description faithful.
5. Convert the relevant links into a clean reference-style block at the end of the page using this pattern:
   - `* [Name] - description`
   - `[Name]: https://example.com "Optional title"`
   - sort the items alphabetically in the reference list, and keep the link definitions in the same order as they appear in the list.
6. Prefer `[Name]` labels that are clear and concise, and keep the descriptions useful for technical readers.

## Scope

- Keep work within documentation and wording improvements.
- Use only links that already exist in the page or are clearly implied by the page's current content.
- Give particular care to [Home.md](../../../Home.md), the wiki's main entry point.
- Do not propose code changes, Gradle tasks, CI, tests, or unrelated development advice.
