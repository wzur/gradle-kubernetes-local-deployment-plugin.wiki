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
3. If the page already has a `References` section, update it instead of adding duplicates.
4. Convert the relevant links into a clean reference-style block at the end of the page using this pattern:
   - `* [Name] - description`
   - `[Name]: https://example.com "Optional title"`
   - keep items in the order they appear in the page, unless a more logical order is obvious.
5. Prefer `[Name]` labels that are clear and concise, and keep the descriptions useful for technical readers.
6. Improve grammar, punctuation, and readability around the surrounding prose without changing the author's intent.
7. Keep the final Markdown clean, readable, and consistent with the rest of the wiki.

## Scope

- Keep work within documentation and wording improvements.
- Use only links that already exist in the page or are clearly implied by the page's current content.
- Give particular care to [Home.md](../../../Home.md), the wiki's main entry point.
- Do not propose code changes, Gradle tasks, CI, tests, or unrelated development advice.
