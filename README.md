# Watercooler Labs Homebrew tap

```sh
brew install watercooler-labs/pkg/toggl-cli
toggl --version
```

If Homebrew requires explicit trust, review the [formula](Formula/toggl-cli.rb)
and run `brew trust --formula watercooler-labs/pkg/toggl-cli` first. To update
an existing install, run `brew update` then `brew upgrade toggl-cli`.

macOS installs the upstream Apple Silicon or Intel release archive. Linux builds
from the tagged source with the committed Cargo lockfile rather than relying on
the glibc version used by upstream binaries. `--HEAD` builds from `main`.
Bash, Zsh and Fish completions are included.

## Updating toggl-cli

After upstream publishes a stable [release](https://github.com/watercooler-labs/toggl-cli/releases),
its metadata workflow can dispatch [the update workflow](https://github.com/watercooler-labs/homebrew-pkg/actions/workflows/publish.yml).
To run it manually or retry a failed update:

```sh
gh workflow run publish.yml --repo watercooler-labs/homebrew-pkg --ref main -f tag=v0.7.0
```

Use the latest stable tag. The workflow checks `VERSION` and both macOS
checksum files against GitHub's ZIP digests, then pins the Linux source archive.
It installs and tests the same candidate formula on Apple Silicon, Intel and
Linux. Only a dispatch on `main` can push the tested formula. PRs and pushes
run the tests without publishing. No cross-repository write token is stored
in this tap.

A repeat run for the same version verifies the pins and makes no commit. A
version downgrade or a checksum change for the same version fails. Investigate
changed artifacts rather than accepting new hashes automatically. If `main`
advanced during testing, retry from the new tip instead of force-pushing.

To check locally with Python 3 and the GitHub CLI:

```sh
python3 -B -m unittest discover -s scripts
python3 scripts/update.py v0.7.0  # writes only Formula/toggl-cli.rb for a newer release
git diff -- Formula/toggl-cli.rb
```
