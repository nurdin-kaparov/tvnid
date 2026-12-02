# SPDX-FileCopyrightText: 2026 Nurdin Kaparov
# SPDX-License-Identifier: Apache-2.0
"""Stage only explicitly authorized files; build and inspect actual packages."""
import argparse
import hashlib
import json
import shutil
import subprocess
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def stage(destination: Path) -> None:
    destination = destination.resolve()
    # Never stage onto the workspace, this source tree, or a nonempty directory.
    if destination == ROOT or destination in ROOT.parents or ROOT in destination.parents:
        raise ValueError("Output must be outside the public source tree and its ancestors")
    destination.mkdir(parents=True, exist_ok=True)
    if any(destination.iterdir()):
        raise ValueError("Staging directory must be empty")
    entries = json.loads((ROOT / "public-files.json").read_text())
    for target, source in entries.items():
        for value in (target, source):
            path = Path(value)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(f"Unsafe allowlist path: {value}")
        source_path = ROOT / source
        # The private workspace keeps this already-public reference in docs/.
        # Only this exact document can come from outside the SDK source root.
        if source == "docs/llms-full.txt" and not source_path.exists():
            source_path = ROOT.parent / "docs/llms-full.txt"
            if source_path.is_symlink() or not source_path.is_file():
                raise ValueError("Missing authorized public full-text guide")
            output = destination / target
            output.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source_path, output)
            continue
        if source_path.is_symlink() or not source_path.is_file() or not source_path.resolve().is_relative_to(ROOT):
            raise ValueError(f"Unsafe or missing source: {source}")
        output = destination / target
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source_path, output)


def verify_archive(path: Path, suffixes: set[str]) -> list[str]:
    if path.suffix == ".whl":
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            if any(info.is_dir() is False and (info.external_attr >> 16) & 0o170000 == 0o120000
                   for info in archive.infolist()):
                raise ValueError("Symlinks are forbidden in wheel")
    else:
        with tarfile.open(path) as archive:
            names = []
            for member in archive.getmembers():
                if member.isdir():
                    continue
                if not member.isfile():
                    raise ValueError("Links and special files are forbidden in packages")
                names.append(member.name)
    for name in names:
        if Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError(f"Unsafe archive entry: {name}")
    actual = set(names)
    if path.suffix == ".whl":
        expected = {
            "tvnid_client/__init__.py",
            "tvnid_client-0.1.0.dist-info/METADATA",
            "tvnid_client-0.1.0.dist-info/WHEEL",
            "tvnid_client-0.1.0.dist-info/top_level.txt",
            "tvnid_client-0.1.0.dist-info/RECORD",
            "tvnid_client-0.1.0.dist-info/licenses/LICENSE",
        }
    else:
        prefix = "package/" if path.name.endswith(".tgz") else "tvnid_client-0.1.0/"
        expected = {prefix + item for item in suffixes}
    if actual != expected:
        raise ValueError(f"Unexpected archive members in {path.name}: extra={actual-expected}, missing={expected-actual}")
    return sorted(actual)


def build(output: Path) -> None:
    stage_dir = output / "repository"
    stage(stage_dir)
    package_dir = output / "packages"
    package_dir.mkdir()
    python_dir = stage_dir / "sdks/python"
    # Setuptools is the only build-time dependency; the SDK itself has none.
    subprocess.run([
        "python3", "-c",
        "from setuptools.build_meta import build_sdist,build_wheel;"
        f"build_sdist({str(package_dir)!r});build_wheel({str(package_dir)!r})",
    ], cwd=python_dir, check=True)
    subprocess.run(["npm", "pack", "--ignore-scripts", "--pack-destination", str(package_dir)],
                   cwd=stage_dir / "sdks/javascript", check=True)
    report = {}
    for package in package_dir.iterdir():
        sdist_files = {
            "LICENSE", "PKG-INFO", "README.md", "pyproject.toml", "setup.cfg",
            "tvnid_client/__init__.py", "tvnid_client.egg-info/PKG-INFO",
            "tvnid_client.egg-info/SOURCES.txt", "tvnid_client.egg-info/dependency_links.txt",
            "tvnid_client.egg-info/top_level.txt",
        }
        npm_files = {"LICENSE", "README.md", "package.json", "index.js", "index.d.ts"}
        files = verify_archive(package, npm_files if package.suffix == ".tgz" else sdist_files)
        report[package.name] = {"sha256": hashlib.sha256(package.read_bytes()).hexdigest(), "files": files}
    (output / "artifact-audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    build(arguments.output.resolve())
