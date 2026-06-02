# Changelog

## [0.1.0] - 2026-06-02

### Added

- Initial release: record, list, and mark pledges as done.
- `pledge new <content> --from <name> --to <name>` — record a new pledge.
- `pledge list [--status pending|done] [--from <name>]` — list pledges with optional filtering.
- `pledge done <pledge-id>` — mark a pledge as completed.
- Data stored in `.pledges.json` (JSON format, excluded from git).
- Output uses Markdown format for readability.
- Zero external dependencies, pure Python 3.8+.
- 11 tests covering load/save, new, done, list, empty, and edge cases.
