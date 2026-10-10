---
name: wiki-page-link-audit
description: Check external links on a specified wiki page for valid destinations, title/description consistency, and broken references without modifying the page.
arguments:
  - name: page
    description: Path to the wiki page to audit, such as Home.md or docs/Getting-Started.md.
    required: true
    hint: Home.md
---

# Wiki Page Link Audit

Use this skill when reviewing a specific wiki page for link integrity.

## Input

Provide the target wiki page as the `page` argument, for example:

- `page: Home.md`
- `page: docs/Getting-Started.md`
- `page: ./README.md`

The skill must audit the page that is named in the `page` argument.

## Goal

Verify that each external link in the specified wiki page points to a valid page, that the destination matches the link text or reference description, and that the target is still reachable.

## Rules

- Do not edit the wiki page.
- Report only problems.
- Validate the actual URL target, not just the markdown syntax.
- Check whether the link label or reference description is consistent with the destination page topic/title.
- Prefer factual evidence from HTTP status, final URL, and page title where possible.
- If a link is broken, stale, or mismatched, document the issue clearly and briefly.
- Apply the same audit to any page in the wiki, not just Home.md.

## Workflow

1. Read the page specified by the `page` argument.
2. Collect all external URLs on that page.
3. Request each URL and note status, final redirect target, and page title if available.
4. Compare the link label/reference description with the destination title/topic.
5. Report any invalid, redirecting-to-incorrect, or misleading links.
6. Do not propose or apply fixes unless the user asks for them.

Note: when using Python commands for validation or scripts in this skill, prefer `python3` over `python`.

## Output format

Summarize findings as a short checklist:

- URL
- Status/result
- Problem type (broken, redirect, mismatch, stale, etc.)
- Brief explanation

If no issues are found, say so explicitly.
