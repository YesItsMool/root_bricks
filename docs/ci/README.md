# CI draft - install instructions

`python-package.yml` in this folder is the safe replacement for the
current live workflow, which **publishes to PyPI on every push to main**.

To install (one minute, repo owner):

1. On GitHub, open `.github/workflows/python-package.yml`, replace its
   contents with `docs/ci/python-package.yml`, commit to main.
   (That commit itself will trigger the OLD workflow one last time -
   do it when you are ready for a publish, or first disable Actions
   for the repo, replace the file, then re-enable.)
2. Optionally set up PyPI trusted publishing for the `pypi` environment
   so releases publish without a stored token.

After install: pushes/PRs run tests+lint+build on
Windows/macOS/Linux x Python 3.10-3.13; publishing happens only when
you publish a GitHub Release.
