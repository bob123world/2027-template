# 0004. Project files stay out of updates

**Status:** accepted

## Situation

Documents and code belong to the project after the start. An update must not change them, and must not bring
back a starter file that was deleted on purpose.

## Decision

`copier.yml` leaves these files out during an update, with `_exclude` and the condition
`_copier_operation == 'update'`.

## Alternatives

- `_skip_if_exists`. This keeps changed files, but a test showed that deleted files come back. Only
  `CHANGELOG.md` uses it, because that file must appear when a project moves to full checks.
- Merge everything. That gives conflicts in files the template has no business with.

## Consequences

Improvements to starter documents, and starter documents added later, only reach new projects. Mention them in
the changelog, so people can copy them by hand.
