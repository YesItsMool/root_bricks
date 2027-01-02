# root_bricks platform upgrade — research

Date: 2026-12-29. Scope: compare cookiecutter, copier, `hatch new` / `uv init`,
create-vite, and briefly Yeoman, projen and Nx; decide what root_bricks should
adopt vs skip. Sources are official docs/repos, cited inline and listed at the
end. No star counts or version claims are made unless a cited source states them.

> **Status note (v0.3.x reconciliation):** Built-in bricks ship with no
> `[hooks]`, and arbitrary remote template downloads remain permanently
> excluded. The v3 engine supports strictly **opt-in** local/plugin
> `[hooks] post_apply` (require `--allow-hooks` / `run_hooks=True`, default
> 300s timeout) and **opt-in** `root_bricks.bricks` entry-point plugins
> (require `--allow-plugins` / `include_entry_points=True`); neither executes
> by default. See [SECURITY.md](../SECURITY.md) and ADR-0007 in
> [ARCHITECTURE.md](ARCHITECTURE.md).

## TL;DR verdict

1. **Do not become a generic template engine.** Cookiecutter and especially
   Copier already own "render any template, prompt, update it later." Competing
   there is a losing, undifferentiated fight.
2. **root_bricks' defensible niche is opinionated full-stack assembly:**
   pick frontend + backend + database, get one linked project (matching env
   vars, ports, CORS/API base URL, DB connection, docker-compose, README with
   exact run steps) from one beginner-friendly command, with no need to find,
   vet or learn a third-party template first.
3. **Borrow Copier's lifecycle ideas, create-vite's UX, and uv/Hatch's
   restraint** — answers file, typed/validated prompts, presets, `--yes` /
   non-interactive parity, dry-run/diff, safe built-in post-steps, doctor checks.
   Skip arbitrary remote templates/hooks, monorepo task-running, and
   config-as-code synthesis.
4. **The make-or-break risk is not features, it is template truth:** every
   advertised combination must actually install and run, on Windows, Linux and
   macOS, or the "linked" claim collapses. Fewer, verified stacks beat a wide,
   shallow matrix.

## Where root_bricks stands (Phase 1 baseline)

From the local repo README/pyproject (alpha 0.1.0, Python ≥3.9, Jinja2 only):

- Frontend: React, Angular, Vue, Base (HTML/CSS/JS)
- Backend: Django, Flask, Express, Spring, PHP
- Database: PostgreSQL, MySQL, SQLite, MongoDB
- Common files: README, Dockerfile, docker-compose, Makefile, LICENSE,
  `.gitignore`, `.env` template; frontend/backend linked with matching config
- CLI: `root-bricks run --project_name … --frontend … --backend … --database …
  --environment …` plus `root-bricks interactive`; 174 tests passing (per brief)

That is 4 × 5 × 4 = **80 advertised combinations** before environment variants.
No competitor below promises that matrix; they either render one template well
or scaffold one layer well. The matrix is both the pitch and the maintenance debt.

## Comparison matrix

| Dimension | Cookiecutter | Copier | Hatch `new` / uv `init` | create-vite | Yeoman / projen / Nx |
|---|---|---|---|---|---|
| Job | Render any project template | Render + **update** templates over time | Scaffold one Python project/package | Scaffold one frontend app | Generator framework / config synthesis / monorepo platform |
| Templating | Jinja2 everywhere, incl. file/dir names [1] | Jinja2, `.jinja` suffix opt-in per file, templated names [4] | Built-in only; no user templates (Hatch config toggles) [6] | Built-in presets copied; no user templating | EJS (Yeoman) / typed code (projen) / plugin generators (Nx) [9][10][11] |
| Prompts | Keys of `cookiecutter.json`, defaults, choices, `__prompts__` labels, `--no-input` [1] | Typed questions (`bool/int/str/…`), help, choices, validators, `when` conditions, secret/multiline [3] | Flags/config, essentially non-interactive | Short interactive flow (name, framework, variant) or `--template` + `--no-interactive` [7] | Inquirer prompts (Yeoman); flags/presets (Nx) [9][11] |
| Hooks / tasks | `pre_prompt`, `pre_gen_project`, `post_gen_project` Python/shell scripts [1] | `_tasks` after generate/update; `_migrations` between versions [3] | None exposed | None; install/run left to user | Run-loop phases (Yeoman); synth tasks (projen); generators (Nx) |
| Update / replay | Replay answers (`--replay`) to regenerate; no in-place template update [1] | **First-class:** `.copier-answers.yml` + Git tags + `copier update` (smart diff, conflict markers/`.rej`), `recopy`, `check-update` [2] | N/A — one-shot, then the tool manages env/deps, not files | N/A — one-shot | projen re-synthesises config on every run [10]; Nx generators can modify existing workspaces [11] |
| Config | `~/.cookiecutterrc` default context, cloned-template dir [1] | `copier.yml` settings (`_`-prefixed) + answers, CLI/API overrides [3] | Hatch `config.toml` template defaults (author, licences, tests/CI/src-layout, `--cli`) [6]; uv flags (`--app/--lib/--bare/--build-backend`) [5] | Package-manager choice is the config | `.yo-rc.json` (Yeoman); `.projenrc.*` (projen); `nx.json` (Nx) |
| Extensibility | Any local/Git/Mercurial template; Jinja extensions; Python API [1] | Any local/Git template, multiple templates per project via separate answers files, Jinja filters [3][4] | Build-backend choice (uv); template plugins (Hatch) [5][6] | Community templates via external tools (e.g. tiged), not built in [7] | npm generator ecosystem; projen project types; Nx plugins/presets [9][10][11] |
| Cross-platform | Officially Windows/macOS/Linux [1] | Python + Git; update flow assumes Git on both sides [2] | Python tooling; uv ships per-platform binaries | Node ≥20.19+/22.12+ per current docs; any package manager [7] | Node-centric |
| Batteries included? | No — template author decides everything | No — template author decides everything | Deliberately minimal (src layout, pyproject, README) [5][6] | Deliberately minimal "basic template" [7] | Opinionated within their domain |

## Tool-by-tool: strengths, gaps, lesson for root_bricks

### Cookiecutter — the incumbent generic renderer
Strengths: Jinja2 for contents **and** paths, unlimited nesting, prompts with
defaults/choices, pre/post hooks, replay files, user default context, local or
remote (Git/Mercurial) templates, Python API, official cross-platform support [1].
Gaps: generation is one-shot — replay regenerates, it does not merge template
evolution into an edited project (that gap is exactly why Copier and wrappers
exist); validation is mostly "write a hook"; conditional files often need hook
cleanup; hooks are arbitrary code from the template, so trust is on the user.
**Lesson:** adopt replay/answers + `__prompts__`-style friendly labels + default
context. Skip remote-template fetching and arbitrary hooks (security + scope).

### Copier — the lifecycle benchmark
Strengths: typed questions with validators, conditional questions/choices,
secret answers not persisted, tasks and versioned migrations, and the update
model: answers file + Git-tagged template + Git-versioned destination →
`copier update` re-renders old and new, diffs, reapplies your changes, surfaces
conflicts as inline markers or `.rej` files; `recopy` as escape hatch;
`check-update` for automation [2][3]. Only `.jinja`-suffixed files are rendered,
so binary/plain files pass through safely [4].
Gaps: complexity is real — update correctness depends on Git hygiene, never
hand-editing the answers file, and templates staying "pure and simple" or
replay breaks [2]. It is still bring-your-own-template: a beginner must find a
good full-stack template before Copier helps at all.
**Lesson:** this is the feature set to mine — answers file, validators,
`when`-style conditional prompts, skip-if-exists, update *check*, diff preview.
But implement a **simpler subset** (see roadmap): full three-way merge is a
product in itself.

### Hatch `new` / uv `init` — restraint and standards
Hatch scaffolds a Python package from user config (author, SPDX licences,
tests/CI/src-layout toggles, `--cli` Click flag) and then manages envs/builds [6].
uv `init` offers exactly two shapes — application (default) and library
(`--lib`) — plus `--no-package`/`--bare` and `--build-backend` choices, src
layout, `.python-version`, entry point, and refuses to init over an existing
`pyproject.toml` [5].
Gaps (by design): Python-only, single-project, no frontend/DB, no prompts worth
speaking of, no template updates.
**Lesson:** (a) opinionated defaults + a few well-named flags beat a prompt
marathon; (b) refuse/confirm before overwriting existing projects; (c) generate
*standards-shaped* output (pyproject, src layout) so uv/Hatch users feel at home;
(d) never try to replace their env/dependency management — interoperate
(e.g. emit `uv.lock`-friendly pyproject, document `uv run …`).

### create-vite — UX benchmark for beginners
Strengths: one command via any package manager, 3-question interactive flow,
equivalent non-interactive form (`--template react-ts`, `--no-interactive`),
predictable preset names (`vanilla/vue/react/preact/lit/svelte/solid/qwik`,
`-ts` variants, React compiler variants in current docs), scaffold into `.`,
then clear next steps [7]. It explicitly calls itself "a tool to quickly start
a project from a basic template" and pushes richer setups to community
templates [7].
Gaps: frontend only; no backend/DB linking; no updates; templates are minimal
starters, not working full-stack apps; Node version floor moves with majors [7].
**Lesson:** copy the interaction contract exactly — interactive and flag modes
must be perfect mirrors, preset names predictable, defaults sane, final output
= exact next commands. root_bricks' edge is doing this for the *whole stack*,
not one layer. Also: do not hand-roll React/Vue templates that drift from
create-vite's; either keep them deliberately tiny-and-labelled or delegate
(see risks).

### Yeoman, projen, Nx — relevant, mostly as warnings
- **Yeoman:** generator framework (Inquirer prompts, mem-fs in-memory writes
  with conflict resolution, `.yo-rc.json` stored answers, composable
  generators) [8][9]. Lesson worth taking: **stage all writes in memory, show
  conflicts, commit once** — no half-generated projects. Skip: building a JS
  generator ecosystem/plugin API now.
- **projen:** "not a one-off generator" — project config is synthesised from a
  typed `.projenrc` definition and re-synthesised on every run [10]. Powerful
  for fleets, hostile to beginners (generated files you must not edit).
  Lesson: a single source-of-truth config file is good; owning the user's
  files forever is not. Skip config-as-code.
- **Nx:** monorepo platform — `create-nx-workspace` presets, plugin generators
  that add/modify apps and libs in an existing workspace, task orchestration
  and caching [11]. Lesson: "add a layer later" (`root-bricks add …`) is a
  genuinely useful idea. Skip: workspaces, task graphs, caching, plugins —
  that is a different product for teams, not beginners.

## Adopt vs skip

### ADOPT (with reason)
1. **Answers file in the generated project** (`.root-bricks.yml`): stack
   choices, root_bricks version, template version, created date. Enables
   replay, `add`, update-check and support ("paste your answers file").
   Copier proves the pattern [2]; Cookiecutter's replay proves demand [1].
   Never store secrets in it (Copier's `secret: true` idea [3]).
2. **Typed, validated prompts with help text and conditions** — e.g. only ask
   DB port/credentials shape when relevant; reject invalid project names
   *before* writing anything (Copier validators/`when` [3], vs Cookiecutter
   hook-based validation [1]).
3. **Preset names + flag/interactive parity** (create-vite contract [7]):
   `root-bricks run myapp --preset mern`, `--yes` for all-defaults, every
   prompt answerable by flag, every flag reflected in the answers file.
4. **Dry-run + diff preview** (`--dry-run` prints file tree + diffs, writes
   nothing) and **staged writes with conflict policy** (Yeoman mem-fs idea
   [8]): existing dir → refuse, `--force`, or skip-if-exists per file class;
   never silently overwrite user edits.
5. **Safe built-in post-steps instead of hooks:** optional `git init`,
   dependency install, and DB/docker bring-up as *named, inspectable* steps
   with `--no-install`-style opt-outs. No arbitrary code execution.
6. **User defaults config** (`~/.config/root-bricks/config.toml` or platform
   equivalent): author, licence, preferred stack/package manager — Hatch and
   Cookiecutter both show this is expected [1][6].
7. **`doctor` command:** check Python/Node/Java/PHP/Docker presence and
   versions for the chosen stack, with install hints per OS. Beginners fail
   here, not at templating.
8. **Update *awareness* before update *merging*:** `root-bricks check-update`
   comparing answers-file version to current (Copier `check-update` [2]),
   plus regeneration into a temp dir + diff so users can cherry-pick.
9. **Standards-shaped output:** pyproject/src-layout for Python backends [5][6],
   `.env.example` (never a committed real `.env`), pinned-ish dependency
   versions with a stated update cadence, healthchecks in docker-compose.
10. **Template test matrix in CI:** generate → install → boot → smoke-test
    (frontend serves, backend `/health`, DB connects) for supported combos on
    Windows/Linux/macOS. This is the credibility feature.

### SKIP (with reason)
1. **Arbitrary remote templates / template marketplace** — security surface
   (hooks = code execution), support burden, and head-on competition with
   Cookiecutter/Copier ecosystems. Revisit only via a *declarative, no-code*
   local template folder if demand appears.
2. **Full three-way template update/merge (Copier-grade)** — hard, conflict-
   prone, needs Git-everywhere assumptions [2]. Ship check + diff-regenerate
   first; merge only if users actually ask with real projects.
3. **Monorepo/workspace platform, task runner, caching (Nx)** and
   **config-as-code synthesis (projen)** — different user, different product;
   both punish beginners [10][11].
4. **Plugin/generator ecosystem (Yeoman-style)** — premature API commitment;
   internal stack modules behind a clean interface first, entry-points later.
5. **Replacing uv/Hatch/create-vite** — do not manage Python envs/deps or
   frontend builds. Emit projects those tools run happily; optionally *call*
   them when present, with graceful fallback.
6. **More stacks before verified stacks** — no new frontend/backend/DB until
   the current matrix (or a declared subset) passes boot tests cross-platform.

## Honest positioning

**Claim that can be defended:** "One command, a linked full-stack starter —
frontend, backend and database already wired together (env, ports, API URL,
CORS, compose), with the exact commands to run it. No template hunting."

- vs Cookiecutter/Copier: they are engines; root_bricks is a *product* with
  batteries included. A Copier user still needs a maintained full-stack
  template; root_bricks is that template, curated, for several stacks.
- vs create-vite / uv / Hatch: they scaffold one layer excellently and stop.
  root_bricks' value is precisely the seams between layers, where beginners
  actually get stuck.
- vs Nx/projen: those serve teams standardising many projects; root_bricks
  serves one person starting one project, then gets out of the way (generated
  code is theirs to edit, no re-synthesis, no workspace lock-in).

**Distinctiveness is conditional, not automatic.** "Multi-stack" alone is not
a moat — anyone can copy folders. It becomes distinctive only if (a) linking
is demonstrably correct (one-command boot, smoke-tested), (b) choices are
guided (presets, doctor, sane defaults) rather than a raw 80-combo grid, and
(c) templates stay current. Beginner-friendly must be measured: time from
install to running app, on a clean Windows machine, by someone who has never
seen the tool.

Suggested one-liner for README: *"root_bricks — pick a frontend, backend and
database; get one linked, runnable full-stack project. Batteries included, no
template hunting."* Avoid "cookiecutter alternative" as the headline (it
invites the generic-engine comparison root_bricks should not fight), though
the keyword can stay in package metadata.

## Risks

1. **Combinatorial maintenance (highest):** 80 combos × framework/DB version
   churn. Mitigation: tier the matrix — Tier 1 combos boot-tested in CI and
   marketed; Tier 2 generated-but-labelled experimental; drop or hide the rest.
2. **Template rot / shallow starters:** hand-rolled React/Angular/Vue files
   drift from upstream conventions (create-vite presets move fast [7]).
   Mitigation: minimal templates that defer to upstream tooling, scheduled
   template refresh, version pins visible in generated README.
3. **"Linked" overclaim:** if env/ports/CORS/DB wiring fails on first run,
   trust dies immediately — the exact failure mode of presenting unchecked
   output as finished. Mitigation: boot smoke tests as release gate.
4. **Cross-platform breakage:** shell-isms in Makefile/hooks, path separators,
   CRLF, executable bits, case-sensitive filesystems, long paths on Windows.
   Mitigation: pathlib everywhere, no shell post-steps, CI on all three OSes
   (Cookiecutter sets this expectation [1]).
5. **Security:** generated `.env` with real-looking secrets, default DB
   passwords in compose, arbitrary-hook temptation. Mitigation: `.env.example`
   only, clearly-marked dev-only credentials, no code execution from templates.
6. **Scope creep into platform:** update-merge, plugins, marketplace, GUI —
   each is a product. Mitigation: roadmap below; "never" list is explicit.
7. **Dependency on external toolchains:** Node/Java/PHP/Docker absence or old
   versions (cf. Vite's Node floor [7]). Mitigation: `doctor`, graceful
   "generated but not installed" path, never fail generation because install
   failed.
8. **Licence/attribution:** generated LICENSE defaults and template provenance
   must be clean for users to ship their projects.

## Prioritised roadmap

### v2 now (next release — credibility + lifecycle basics)
1. Answers file `.root-bricks.yml` + `--from-answers` replay.
2. Presets (e.g. `mern`, `django-react-postgres`, `flask-vue-sqlite`,
   `spring-angular-mysql` — final set = Tier 1 only) + `--yes`,
   flag/interactive parity, validated prompts with help/conditions.
3. `--dry-run` (tree + diff), staged writes, overwrite policy
   (refuse / `--force` / skip-if-exists), rollback on failure (no half-projects).
4. `doctor` command; post-gen summary with exact run commands per OS;
   optional built-in steps (`git init`, install) with opt-outs.
5. `.env.example` discipline, dev-credential warnings, compose healthchecks,
   backend `/health` endpoint in every backend template.
6. Tier the stack matrix; CI boot smoke tests for Tier 1 on
   Windows/Linux/macOS; label Tier 2 experimental in CLI and README.
7. User defaults config file; `root-bricks list` (stacks/presets/tiers).

### Later (only with user demand / Tier 1 stable)
1. `check-update` + regenerate-to-temp + diff (Copier-lite lifecycle [2]).
2. `root-bricks add <layer>` into an existing root_bricks project (Nx lesson,
   small scope [11]).
3. Declarative local custom templates (no code/hooks), documented schema.
4. Entry-point plugin API for stack modules, once internal interface settles.
5. Optional delegation to create-vite/uv when present, with fallback.
6. Guided "which stack?" quiz in interactive mode for true beginners.

### Never (explicit non-goals)
1. Generic remote-template engine / marketplace competing with
   Cookiecutter/Copier.
2. Arbitrary template hooks or any code execution from template content.
3. Monorepo task orchestration/caching (Nx) or config re-synthesis that owns
   user files (projen).
4. Python env/dependency management (uv/Hatch territory) or frontend build
   tooling (Vite territory).
5. Silent overwrites, committed secrets, or marketing untested combinations
   as supported.

## Sources

1. Cookiecutter docs (README/features): https://cookiecutter.readthedocs.io/en/2.3.1/README.html
2. Copier — Updating a project: https://copier.readthedocs.io/en/stable/updating/
3. Copier — Configuring a template: https://copier.readthedocs.io/en/v9.11.3/configuring/
4. Copier — Creating a template: https://copier.readthedocs.io/en/v9.7.0/creating/
5. uv — Creating projects (`uv init`): https://docs.astral.sh/uv/concepts/projects/init/
6. Hatch — Project templates config: https://hatch.pypa.io/1.9/config/project-templates/
7. Vite — Getting Started / create-vite scaffolding (current docs text): https://vite.dev/llms-full.txt
8. Yeoman — Working with the file system (mem-fs): https://yeoman.io/authoring/file-system
9. Yeoman — Interacting with the user (prompts): https://yeoman.io/authoring/user-interactions
10. projen (package README: config synthesis, not one-off generation): https://npm.io/package/projen
11. Nx — create-nx-workspace reference: https://nx.dev/docs/reference/create-nx-workspace
