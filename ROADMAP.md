# Roadmap

Positioning (see docs/RESEARCH.md): opinionated full-stack assembly -
one command, frontend + backend + database already linked. Not a generic
template engine.

## Now (0.2.x)
- [x] 9 built-in templates, linked MERN, dry-run/force safety, doctor,
      validate, custom local templates, answers file, config defaults
- [x] Install safe CI (`.github/workflows/python-package.yml`) - matrix
      Windows/macOS/Linux x Python 3.10-3.13; publish only on release
- [ ] Real-machine smoke tests on Windows and macOS
- [ ] Tier the legacy stack matrix: Tier 1 boot-tested and marketed,
      Tier 2 labelled experimental

## Next (0.3.x)
- [ ] `root-bricks add <layer>` - add a backend/frontend to an existing
      generated project, wiring env/ports automatically
- [ ] Update awareness: `check-update` compares answers file with the
      installed template version and shows a diff before regenerating
- [ ] Declarative local template packs (multiple templates per directory)
- [ ] docker-compose in linked templates with healthchecks

## Later
- [ ] Template diff/regenerate with conflict prompts (no silent overwrite)
- [ ] Presets (`--preset saas`, `--preset api-only`) with flag parity

## Never
- Remote template downloads or code-executing hooks
- Silent overwrites, committed secrets, marketing untested combinations
- Monorepo task-running / config-as-code synthesis (Nx/projen territory)
