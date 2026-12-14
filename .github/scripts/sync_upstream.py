#!/usr/bin/env python3
"""Update pinned upstream source releases used by the firmware build."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = ROOT / ".github" / "upstream.env"
OPENWRT_REPO = "openwrt/openwrt"
ARGON_REPO = "jerrykuku/luci-theme-argon"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def gh_api(endpoint: str):
    last_error: Exception | None = None
    for attempt in range(1, 4):
        proc = subprocess.run(
            ["gh", "api", endpoint],
            text=True,
            encoding="utf-8",
            errors="replace",
            capture_output=True,
            check=False,
        )
        if proc.returncode == 0:
            try:
                return json.loads(proc.stdout)
            except json.JSONDecodeError as exc:
                last_error = exc
        else:
            last_error = RuntimeError(proc.stderr.strip() or f"gh api {endpoint} failed")
        if attempt < 3:
            time.sleep(2 * attempt)
    raise SystemExit(f"GitHub API request failed: {endpoint}: {last_error}")


def read_env(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise SystemExit(f"Invalid line in {path}: {raw_line}")
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()

    required = {
        "OPENWRT_RELEASE_SERIES",
        "OPENWRT_TAG",
        "OPENWRT_COMMIT",
        "ARGON_TAG",
        "ARGON_COMMIT",
    }
    missing = required - values.keys()
    if missing:
        raise SystemExit(f"Missing keys in {path}: {', '.join(sorted(missing))}")
    return values


def latest_openwrt_release(series: str) -> str:
    releases = gh_api(f"repos/{OPENWRT_REPO}/releases?per_page=100")
    pattern = re.compile(rf"^v{re.escape(series)}\.(\d+)$")
    candidates: list[tuple[int, str]] = []
    for release in releases:
        if release.get("draft") or release.get("prerelease"):
            continue
        match = pattern.fullmatch(release.get("tag_name", ""))
        if match:
            candidates.append((int(match.group(1)), release["tag_name"]))
    if not candidates:
        raise SystemExit(f"No stable OpenWrt v{series}.x release found")
    return max(candidates)[1]


def latest_argon_release() -> str:
    release = gh_api(f"repos/{ARGON_REPO}/releases/latest")
    if release.get("draft") or release.get("prerelease"):
        raise SystemExit("Latest Argon release is not stable")
    tag = release.get("tag_name")
    if not tag:
        raise SystemExit("Latest Argon release has no tag")
    return tag


def commit_for_tag(repo: str, tag: str) -> str:
    data = gh_api(f"repos/{repo}/commits/{tag}")
    sha = data.get("sha", "")
    if not SHA_RE.fullmatch(sha):
        raise SystemExit(f"Unexpected commit SHA for {repo}@{tag}: {sha}")
    return sha


def main() -> int:
    values = read_env(ENV_FILE)
    series = values["OPENWRT_RELEASE_SERIES"]
    if not re.fullmatch(r"\d+\.\d+", series):
        raise SystemExit(f"Invalid OPENWRT_RELEASE_SERIES: {series}")

    updated = {
        **values,
        "OPENWRT_TAG": latest_openwrt_release(series),
        "ARGON_TAG": latest_argon_release(),
    }
    updated["OPENWRT_COMMIT"] = commit_for_tag(OPENWRT_REPO, updated["OPENWRT_TAG"])
    updated["ARGON_COMMIT"] = commit_for_tag(ARGON_REPO, updated["ARGON_TAG"])

    content = (
        "# Upstream source pins used by the firmware workflows.\n"
        "# OPENWRT_RELEASE_SERIES limits automatic updates to a tested stable series.\n"
        f"OPENWRT_RELEASE_SERIES={updated['OPENWRT_RELEASE_SERIES']}\n"
        f"OPENWRT_TAG={updated['OPENWRT_TAG']}\n"
        f"OPENWRT_COMMIT={updated['OPENWRT_COMMIT']}\n"
        f"ARGON_TAG={updated['ARGON_TAG']}\n"
        f"ARGON_COMMIT={updated['ARGON_COMMIT']}\n"
    )

    if content == ENV_FILE.read_text(encoding="utf-8"):
        print(
            f"No upstream changes: OpenWrt {updated['OPENWRT_TAG']}, "
            f"Argon {updated['ARGON_TAG']}"
        )
        return 0

    ENV_FILE.write_text(content, encoding="utf-8")
    print("Updated upstream pins:")
    for key in ("OPENWRT_TAG", "OPENWRT_COMMIT", "ARGON_TAG", "ARGON_COMMIT"):
        if values.get(key) != updated[key]:
            print(f"  {key}: {values.get(key)} -> {updated[key]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
