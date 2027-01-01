# Security Policy

## Supported Versions

| Version | Supported |
|---|---|
| `0.2.x` | Yes |
| `0.1.x` | No (upgrade to `0.2.0`) |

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

- **No remote template downloads or code-executing hooks:** custom templates
  (`--template-dir`) are strictly local directories.
- **No secrets in generated files:** `.env.example` contains placeholders only
  and `.root-bricks.json` never stores credentials.
- **No silent overwrites:** writing into a non-empty directory is refused
  unless `--force` is passed explicitly.
- **Cross-platform safe project names:** validated against Windows reserved
  names and path traversal characters on every OS.
- **Trusted Publishing:** release publishing to PyPI uses OIDC with no
  long-lived API tokens stored in repository secrets.
