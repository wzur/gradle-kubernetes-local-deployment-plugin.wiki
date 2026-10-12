---
name: wiki-proofreading
description: "Proofread changes to this project's wiki pages. Use when reviewing, editing, or checking changed Markdown for grammar, spelling, punctuation, clarity, consistency, and clean formatting while preserving technical meaning."
argument-hint: "[optional page or change to review]"
---

# Wiki Proofreading

Proofread wiki-page changes for this documentation-only repository. Follow the project guidance in [copilot-instructions.md](../../copilot-instructions.md).

## Workflow

1. Determine the requested scope. If the user supplied a page or diff, use it; otherwise identify changed wiki Markdown files from the working-tree and branch diffs.
2. Read each relevant diff with enough surrounding content to understand the passage. Check the full page when needed for terminology, tone, and consistency.
3. Review for:
   - Grammar, spelling, punctuation, and usage.
   - Prefer British English spelling in prose, while preserving spelling in direct quotations, code, proper names, and official titles.
   - Clear, concise wording for technical readers.
   - Consistent terminology and capitalization within the wiki.
   - Heading style should follow sentence case: capitalize only the first word, proper nouns, and standard acronyms; avoid all-caps headings unless the text is an actual acronym or a required UI label.
   - Markdown structure, links, headings, lists, code spans, fenced blocks, and the `References` section format.
   - Trailing whitespace at the ends of prose lines and two or more consecutive empty lines in prose; report their locations. Do not flag whitespace inside code blocks.
   - The `References` section should appear at the end of the page and use reference-style links in the form `* [Name] - description`, with matching definitions like `[Name]: https://example.com "Optional title"`. Prefer `[Name]` over `[Name][reference]`.
   - Do not treat generic or sentence-local labels such as `this example`, `here`, `see docs`, `the page`, or similar phrases as reference candidates. These are not durable citations and should remain inline when they only support the surrounding sentence.
   - Any `References` item or reference-style label definition that is no longer used by the page's prose should be reported as stale. A reference is considered used only when its label appears in a valid reference-style link in the prose, such as `[Text][Reference Name]` or `[Reference Name]` in context. Do not count the reference list itself or the definition block as usage.
   - Accidental changes to technical meaning, intent, or examples.
4. Treat technical details as claims to preserve, not invitations to redesign. Do not invent facts, code, build steps, tooling, or project structure. Flag ambiguity or apparent technical inconsistency rather than guessing at a correction.
5. Report only actionable issues introduced by the changes. For each, identify the page and line, explain the problem briefly, and offer a suggested correction. If an item in the `References` section or a Markdown reference-style link is no longer used in the prose, call it out explicitly and recommend removing the stale entry or definition. If the changes read well, say so concisely.
6. Do not modify files during a proofreading review unless the user explicitly asks for edits. When asked to edit, make only the necessary wording or formatting changes and preserve the author's intent.

## Scope

- Keep work within wiki documentation and wording improvements.
- Give particular care to [Home.md](../../../Home.md), the wiki's main entry point.
- Do not propose code changes, Gradle tasks, CI, tests, or unrelated development advice.
