#!/usr/bin/env python3
"""Build a Blink cask from an approved numbered release and its published hashes."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

REPO = "larinam/blink"
BASE = f"https://github.com/{REPO}"
CASK = Path(__file__).resolve().parents[1] / "Casks/blink.rb"
PART = "(?:0|[1-9][0-9]{0,2})"  # Blink keeps each part below 1000.
VERSION = rf"{PART}\.{PART}\.{PART}"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def api(endpoint):
    return json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}/{endpoint}"]))


def latest_version(release):
    tag = release["tag_name"]
    require(not release["draft"] and not release["prerelease"] and re.fullmatch("v" + VERSION, tag),
            "Expected a public vX.Y.Z numbered release")
    return tag[1:]


def current_version():
    if not CASK.exists():
        return None
    match = re.search(r'^  version "(' + VERSION + r')"$', CASK.read_text(), re.M)
    require(match, "Unexpected version format in the current Blink cask")
    return match[1]


def download(release, name, directory):
    url = f"{BASE}/releases/download/{release['tag_name']}/{name}"
    asset, = [a for a in release["assets"] if a["name"] == name]
    require(asset["browser_download_url"] == url, "Unexpected asset URL")
    target = directory / name
    subprocess.run(["curl", "--fail", "--silent", "--show-error", "--location", "--proto", "=https",
                    "--retry", "3", "--output", str(target), url], check=True)
    data = target.read_bytes()
    require(asset["digest"] == "sha256:" + hashlib.sha256(data).hexdigest(),
            f"GitHub digest mismatch for {name}")
    return data


def package(info, version, revision):
    name = f"Blink-{version}-macos-arm64.zip"
    if tuple(map(int, version.split("."))) <= (1, 1, 3):
        # These releases also had a separate build number.
        build = info["bundle_version"]
        require(re.fullmatch(r"[0-9]+", build), "Invalid build number")
        name = f"Blink-{version}-build.{build}-macos-arm64.zip"
    require(info["notarized"] is True and info["channel"] == "release" and
            info["version"] == version and info["source_revision"] == revision and
            info["archive"] == name and info["checksum"] == "SHA256SUMS.txt" and
            info["minimum_macos"] in ("26", "26.0", "26.0.0"), "Review the release manifest")
    return name


def candidate(release, version, revision):
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        info = json.loads(download(release, "build-info.json", directory))
        name = package(info, version, revision)
        digest = hashlib.sha256(download(release, name, directory)).hexdigest()
        sums = download(release, "SHA256SUMS.txt", directory).decode().strip()
        require(sums == f"{digest}  {name}", "ZIP does not match the published checksum")
    archive = name.replace(version, "#{version}", 1)
    return f'''cask "blink" do
  version "{version}"
  sha256 "{digest}"

  url "{BASE}/releases/download/v#{{version}}/{archive}"
  name "Blink"
  desc "Menu bar reminders for eye and movement breaks"
  homepage "{BASE}"

  depends_on arch: :arm64
  depends_on macos: :tahoe

  app "Blink.app"
end
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", action="store_true", help="Print true only for a newer release")
    args = parser.parse_args()
    release = api("releases/latest")
    version = latest_version(release)
    current = current_version()
    require(not current or tuple(map(int, version.split("."))) >= tuple(map(int, current.split("."))),
            "Refusing a downgrade")
    if args.probe:
        print("true" if current != version else "false")
        return
    revision = api(f"commits/v{version}")["sha"]
    text = candidate(release, version, revision)
    if current == version:
        require(CASK.read_text() == text, "Same version changed, manual review required")
    else:
        CASK.parent.mkdir(exist_ok=True)
        CASK.write_text(text)
    print(f"Verified Blink {version} release metadata and checksums from {revision}")


if __name__ == "__main__":
    main()
