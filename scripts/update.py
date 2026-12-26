"""Update the tap from the latest stable watercooler-labs/toggl-cli release."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
from urllib.request import urlopen

REPO = "watercooler-labs/toggl-cli"
UPSTREAM = f"https://github.com/{REPO}"
FORMULA = Path(__file__).resolve().parents[1] / "Formula/toggl-cli.rb"
NUMBER = r"(?:0|[1-9][0-9]*)"
VERSION = rf"{NUMBER}\.{NUMBER}\.{NUMBER}"
TARGETS = ("aarch64-apple-darwin", "x86_64-apple-darwin")


def download(url):
    with urlopen(url, timeout=60) as response:
        return response.read()


def update(formula, tag, release, fetch=download):
    if not re.fullmatch(f"v{VERSION}", tag):
        raise ValueError("expected a stable tag like v0.7.0")
    if release["draft"] or release["prerelease"] or release["tag_name"] != tag:
        raise ValueError(f"{tag} is not the latest published stable release")

    version = tag[1:]
    (current,) = re.findall(rf'^  version "({VERSION})"$', formula, re.MULTILINE)
    if tuple(map(int, version.split("."))) < tuple(map(int, current.split("."))):
        raise ValueError(f"refusing to downgrade {current} to {version}")

    base = f"{UPSTREAM}/releases/download/{tag}"
    if fetch(f"{base}/VERSION").decode().strip() != version:
        raise ValueError("VERSION does not match the tag")

    # The macOS runners will verify the downloaded ZIPs against these pins.
    # Require GitHub's asset digests and the published checksum files to agree.
    digests = {asset["name"]: asset["digest"] for asset in release["assets"]}
    pins = {}
    for target in TARGETS:
        name = f"toggl-{target}-{version}.zip"
        digest, filename = fetch(f"{base}/{target}.sha256").decode().split()
        if (
            filename != name
            or not re.fullmatch(r"[a-f0-9]{64}", digest)
            or digests.get(name) != f"sha256:{digest}"
        ):
            raise ValueError(f"missing or inconsistent checksum for {name}")
        pins[f"toggl-{target}-#{{version}}.zip"] = digest

    source = fetch(f"{UPSTREAM}/archive/refs/tags/{tag}.tar.gz")
    pins["v#{version}.tar.gz"] = hashlib.sha256(source).hexdigest()

    # Key each pin by its URL rather than relying on the order of the OS blocks.
    result = formula.replace(f'  version "{current}"', f'  version "{version}"')
    for filename, digest in pins.items():
        pattern = rf'(/{re.escape(filename)}"\n +sha256 ")[a-f0-9]{{64}}"'
        result, count = re.subn(pattern, rf'\g<1>{digest}"', result)
        if count != 1:
            raise ValueError(f"expected one formula checksum for {filename}")
    if current == version and result != formula:
        raise ValueError(f"checksums changed for existing version {version}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag")
    args = parser.parse_args()
    release = json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}/releases/latest"]))
    original = FORMULA.read_text()
    updated = update(original, args.tag, release)
    if updated == original:
        print(f"Already at {args.tag}; checksums match")
    else:
        FORMULA.write_text(updated)
        print(f"Updated {FORMULA.name} to {args.tag}")


if __name__ == "__main__":
    main()
