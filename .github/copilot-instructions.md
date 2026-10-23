# Copilot Instructions

This repository is a documentation-only wiki. Do not treat it as a software project.

## Required behavior

- Fix grammar, spelling, punctuation, and clarity.
- Preserve technical meaning and intent.
- Keep Markdown clean, readable, and consistent.
- Prefer concise, precise wording for technical readers.
- Use the `References` section in [Home.md](../Home.md) as a reference-style link block at the end of the page.
- Format the `References` section as a Markdown list of links using the pattern `* [Name] - description`, followed by a matching definition block such as `[Name]: https://example.com "Optional title"`. Prefer `[Name]` over `[Name][reference]`. If possible, fetch the title from the link target and use it in  the description of the reference in the list item, and the definition block.
- Do not convert links that are only local, explanatory, or illustrative in nature. Generic or sentence-bound labels such as `this example`, `here`, `see docs`, `the page`, or similar phrases are not reference candidates.
- Only convert links that represent durable external references or repeated named concepts. Skip one-off example links, local illustration links, and other links whose purpose is only to point to a nearby example or supporting paragraph.
- Keep GitHub source links to individual lines and partial excerpts inline. A GitHub source link may be converted to a reference only when its label names a complete, identifiable symbol (such as a class, interface, function, or method) and its linked range covers that symbol's full declaration and body. Do not convert a partial excerpt or usage-site link just because its label names a symbol.
- Do not invent code, build steps, tooling, or project structure.

## Scope

- `Home.md` is the main entry point.
- This repo exists to improve documentation for the Gradle Kubernetes Local Deployment Plugin.
- All work should remain within documentation and wording improvements.

## Constraints

- There are no build, test, or lint commands for this repo.
- There is no application code, source tree, or package tooling to maintain.
- Do not propose or add code changes, Gradle tasks, CI steps, or implementation work.
- Do not add generic development advice or unrelated project conventions.
