# Security Policy

## Supported Versions

| Version | Supported |
|---|---|
| `0.3.x` | Yes |
| `0.2.x` | Yes (security fixes only; upgrade to `0.3.x` recommended) |
| `0.1.x` | No (upgrade to `0.3.x`) |

## Reporting a Vulnerability

Please **do not** report security vulnerabilities through public GitHub issues.

Instead, please report them privately via **GitHub Security Advisories**
(`Security` tab → *Report a vulnerability* on
[YesItsMool/root_bricks](https://github.com/YesItsMool/root_bricks/security)),
or email the maintainers directly with reproduction steps:

- `mulchandchandravanshi17@gmail.com`

We aim to acknowledge reports within **72 hours** and share a remediation
plan or fix as quickly as possible.

## Security Design Guarantees

- **Zero remote template downloads:** built-in bricks ship inside the package,
  and custom legacy templates (`--template-dir`) or local brick directories are
  strictly local filesystem paths.
- **Zero default-on code execution:** built-in bricks ship with no `[hooks]`.
  Local or plugin `[hooks] post_apply` commands are skipped by default and run
  only when explicitly enabled via `--allow-hooks` (CLI) or `run_hooks=True`
  (Python API). `--no-hooks` remains accepted as explicit-off and conflicts
  with `--allow-hooks` (exit code `2`). Hook execution enforces a default
  300-second timeout and reports skipped hook counts when omitted.
- **Opt-in entry-point plugins:** installed `root_bricks.bricks` entry-point
  plugins are not loaded by default. Commands such as `list`, `doctor`, `info`,
  `validate`, `explain`, `schema`, `create`, and `add` require `--allow-plugins`
  (CLI) or `include_entry_points=True` (Python API) before importing
  third-party entry-point code.
- **No secrets in generated files:** `.env.example` contains placeholders only,
  `.root-bricks/manifest.json` redacts declared secret variables, and
  `.root-bricks.json` never stores credentials.
- **No silent overwrites:** writing into a non-empty directory refuses to
  overwrite differing unmanaged or user-edited files unless `--force` is passed
  explicitly.
- **Cross-platform safe project names and path containment:** project names are
  validated against Windows reserved names and path traversal characters on
  every OS, and `validate` enforces lockfile path containment inside the
  project root (failing on traversal or symlink escapes).
- **Trusted Publishing:** release publishing to PyPI uses OIDC with no
  long-lived API tokens stored in repository secrets.
