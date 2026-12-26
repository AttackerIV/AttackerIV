# github-profile

## Agent skills

### Issue tracker

Issues and specs live as local markdown files under `.scratch/<feature-slug>/`. See `docs/agents/issue-tracker.md`.

### Triage labels

Uses the five canonical triage labels (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context layout (`GLOSSARY.md` and `docs/adr/` at the repo root, created lazily when terms or decisions crystallise). See `docs/agents/domain.md`.

## Compass

Start from the spec and original tickets under `.scratch/<feature-slug>/` (see `docs/agents/issue-tracker.md`), along with any settled `GLOSSARY.md` and `docs/adr/` decisions. Check dependencies and acceptance criteria before claiming work, and record evidence and unresolved decisions there.

Run `python3 scripts/verify.py && python3 -m unittest discover -s tests -v` before closing a ticket. For delegated work, check `~/.agents/pstack-models.md` and host availability, then verify the receipt and integrated result.

For continued work use `$navigate` with the agreed scope and stop conditions. After each delivery, recheck the goal against evidence. Resume through the current T3 session.
