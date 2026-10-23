---
name: wiki-final-check
description: "Run the wiki's final pre-commit check on a page: update its References section, proofread it, then audit external links. Use when preparing wiki documentation for commit."
argument-hint: "Home.md"
---

# Wiki final check

Run the repository's documentation checks on one wiki Markdown page, in order, before the user commits changes.

## Input

Use the page path supplied by the user as the target for all three steps. If no page is specified, ask which page to check. Do not silently substitute another page.

## Workflow

Run these workflows sequentially. Do not parallelize them: the link audit must check the page after the References review has completed.

1. **Update references.** Read and follow [wiki-reference-section](../wiki-reference-section/SKILL.md) for the target page. Preserve individual-line and partial-excerpt source links inline; follow that skill's exception for links to complete symbols. Preserve raw angle-bracket URLs. Carry any page edits through to the next step.
2. **Proofread.** Read and follow [wiki-proofreading](../wiki-proofreading/SKILL.md) for the updated page. Report actionable issues introduced by the changes. Do not edit the page during proofreading unless the user explicitly asks for proofreading edits; preserve any findings for the final summary.
3. **Audit links.** Read and follow [wiki-page-link-audit](../wiki-page-link-audit/SKILL.md) for the final page state. Use the required repository helper script:

   ```bash
   python3 .github/scripts/audit_wiki_links.py <page>
   ```

   Review the script's status, final URL, and title results, then assess whether destinations match their link text or reference descriptions. Report inaccessible or inconclusive checks rather than treating them as successful.

## Completion

- Summarize the outcome of each step in the order run.
- Clearly identify any remaining proofreading or link-audit issues that the user should address before committing.
- Do not stage or commit changes.
- Do not run builds, tests, CI, or other checks; this repository is a documentation-only wiki.
