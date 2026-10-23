---
name: wiki-reference-section
description: "Create or fix a reference section for wiki pages by consolidating existing links into a proper reference-style block at the end of the page."
argument-hint: "[page or section to update]"
---

# Wiki Reference Section

Create or update the `References` section for this documentation-only wiki. Follow the project guidance in [copilot-instructions.md](../../copilot-instructions.md).

## Workflow

1. Identify the target page and locate all existing inline links that are relevant to the content.
2. Do not convert GitHub source links that point to an individual line or partial excerpt; keep these source-location links inline. Exception: a link may be converted when its label names a complete, identifiable symbol—such as a class, interface, function, or method—and the linked range covers that symbol's full declaration and body. Do not convert links to a partial excerpt, a usage site, or an individual line just because the label names a symbol. Continue to manage whole-file GitHub links and external documentation links.
3. Never convert any raw link inside `<` and `>`.
4. Never convert inline links that are only local, explanatory, or illustrative in nature. Generic or sentence-bound labels such as `this example`, `here`, `see docs`, `the page`, or similar phrases are not reference candidates.
5. Only convert links that represent durable external references or repeated named concepts. Skip one-off example links, local illustration links, and other links whose purpose is only to point to a nearby example or supporting paragraph.
5a. Do not treat [Casey Muratori] and [The Pragmatic Engineer] as reference-section candidates. They are intentionally kept as inline narrative links and must not be converted into or reprocessed as `References` entries in future runs.
6. Preserve the original technical meaning, intent, and source context; do not invent new references or facts.
7. Preserve the visible text of every existing inline link when converting it to reference style. Do not replace an author's wording with a page title or a more canonical label. If the visible text differs from the reference entry name, use `[existing link text][Reference Name]`; use the shortcut form `[Reference Name]` only when it preserves the existing visible text. Multiple links to the same URL may retain different visible text while sharing one reference definition.
8. If the page already has a `References` section, do not add a second one; instead, add or update the missing reference entries and convert relevant inline links without changing their visible text.
9. When adding a reference entry, fetch the target URL content if needed to confirm the title and write a concise, accurate description; use the page's existing wording and context to keep the description faithful.
10. Convert the relevant links into a clean reference-style block at the end of the page using this pattern:
    - `* [Name] - description`
    - `[Name]: https://example.com "Optional title"`
    - sort the items alphabetically in the reference list, and keep the link definitions in the same order as they appear in the list.
    - A reference is considered present only when it has both a list item in the `References` section and a matching definition. A bare definition alone does not count as being present in the section, and a bare list item without a matching definition is incomplete.
11. Treat any reference item or definition that is no longer used in the prose as stale and recommend removing it.
12. Prefer clear, concise reference entry names and useful descriptions. Prefer `[Name]` when it preserves the prose; when it would change existing visible link text, preserve that text with `[existing link text][Name]` instead.

For example, if `[recommended way](URL)` and `[Gradle recommendation](URL)` point to the same target, keep both phrases as written and let both link to one canonical reference entry, such as `[Composite Builds recommendation]`.

## Scope

- Keep work within documentation and wording improvements.
- Use only links that already exist in the page or are clearly implied by the page's current content.
- Keep GitHub source links to individual lines and partial excerpts inline. Complete-symbol links may be converted only when the label names an identifiable symbol and the linked range covers its full declaration and body.
- Give particular care to [Home.md](../../../Home.md), the wiki's main entry point.
- Do not propose code changes, Gradle tasks, CI, tests, or unrelated development advice.
