# Repository Claude Skills

This directory stores repository-level collaboration skills, which are version control assets.

- True Source of Rules: Repository root directory `AGENTS.md`
- Compatibility Entry: Root directory `CLAUDE.md` (should be a soft link pointing to `AGENTS.md`)
- Skills in this directory must remain consistent with `AGENTS.md`
- `.claude/reviews/` belongs to local analysis outputs and is not a true source of rules

If it is necessary to support other agent directories (such as `.agents/skills/` or `.github/skills/`) in the future, a single true source should be identified first, and synchronization should be performed via scripts or mirrors, rather than manually maintaining multiple synonymous versions in the long term.
