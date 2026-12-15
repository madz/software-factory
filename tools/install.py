"""Install, update or uninstall Software Factory. Requires Python 3 and curl."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

BASE = "https://github.com/madz/software-factory/releases/latest/download/"
PACK = ("software-factory", "factory-design", "factory-plan", "factory-swarm",
        "factory-build", "factory-review", "factory-pr", "factory-merge")
DOWNLOADS = {"chatgpt": "software-factory.zip", "markdown": "software-factory.md"}


def fetch(name):
    return subprocess.check_output(["curl", "-qfsSL", "--proto", "=https",
                                    "--max-time", "90", BASE + name])


def download(name):
    data = fetch(name)
    expected = f"{sha256(data).hexdigest()}  {name}".encode()
    if expected not in fetch("SHA256SUMS").splitlines():
        raise ValueError(f"Checksum mismatch for {name}. Retry the download.")
    return data


def unpack(data, stage):
    with zipfile.ZipFile(BytesIO(data)) as archive:
        for member in archive.infolist():
            parts = member.filename.split("/")
            if (parts[0] not in PACK or any(p in ("", ".", "..") or "\\" in p for p in parts)
                    or not (parts[-1].endswith(".md") or parts[-1] == "LICENSE")):
                raise ValueError(f"Unexpected file in release archive: {member.filename!r}")
            target = stage.joinpath(*parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as out:
                out.write(archive.read(member))
    check_names(stage)


def check_names(root):
    for name in PACK:
        skill = root / name / "SKILL.md"
        lines = skill.read_bytes().splitlines() if skill.is_file() else []
        header = lines[1:lines.index(b"---", 1)] if b"---" in lines[1:] else []
        if lines[:1] != [b"---"] or f"name: {name}".encode() not in header:
            raise ValueError(f"Missing or unrecognized skill: {skill}")


def contents(root):
    files = {}
    for name in PACK:
        folder = root / name
        for item in folder.rglob("*"):
            if item.is_symlink() or not (item.is_dir() or item.is_file()):
                raise ValueError(f"Cannot replace a link or special file: {item}")
            if item.is_file():
                files[item.relative_to(root)] = item.read_bytes()
    return files


def apply_changes(dest, stage, *, existing, uninstall):
    # Save local edits before touching the live folders. Rename on the same
    # filesystem so a failed swap can restore the originals without copying.
    old = stage / "previous"
    old.mkdir()
    if existing:
        root = Path.home() / ".local/state/software-factory"
        root.mkdir(parents=True, exist_ok=True)
        backup = Path(tempfile.mkdtemp(prefix="backup.", dir=root))
        for name in PACK:
            shutil.copytree(dest / name, backup / name, symlinks=True)
        print(f"Previous skills saved in {backup}", flush=True)
    moved, installed = [], []
    try:
        if existing:
            for name in PACK:
                (dest / name).rename(old / name)
                moved.append(name)
            if contents(old) != contents(backup):
                raise ValueError("Skills changed during backup. Check the installation and retry.")
        if uninstall:
            return
        for name in PACK:
            (stage / name).rename(dest / name)
            installed.append(name)
    except BaseException:
        for name in reversed(installed):
            (dest / name).rename(stage / name)
        for name in moved:
            (old / name).rename(dest / name)
        raise


def manage_pack(dest, *, uninstall):
    if dest.is_symlink() or dest.parent.is_symlink():
        raise ValueError(f"Refusing a linked skill directory: {dest}")
    if not uninstall:
        data = download("software-factory-pack.zip")
    folders = [dest / name for name in PACK]
    if any(p.is_symlink() for p in folders):
        raise ValueError("A skill folder is a symbolic link. Check the installation manually.")
    existing = any(p.exists() for p in folders)
    if uninstall and not existing:
        print(f"Software Factory is not installed in {dest}. No changes made.")
        return
    license_file = dest / "software-factory/LICENSE"
    if existing and (not all((p / "SKILL.md").is_file() for p in folders)
                     or license_file.is_symlink() or not license_file.is_file()
                     or b"madz and Software Factory contributors" not in license_file.read_bytes()):
        raise ValueError("Incomplete or unfamiliar installation. Check the eight skill folders first.")
    current = contents(dest) if existing else {}
    if uninstall:
        check_names(dest)
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".factory-") as tmp:
        stage = Path(tmp)
        if not uninstall:
            unpack(data, stage)
            if existing and current == contents(stage):
                print(f"Already up to date in {dest}")
                return
            dest.mkdir(exist_ok=True)
        apply_changes(dest, stage, existing=existing, uninstall=uninstall)
    if uninstall:
        print(f"Uninstalled eight skills from {dest}. Open a new session.")
    else:
        print(f"{'Updated' if existing else 'Installed'} eight skills in {dest}. Open a new session.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("provider", choices=["antigravity", "codex", "claude-code", *DOWNLOADS])
    parser.add_argument("--uninstall", action="store_true", help="Back up and remove the local pack")
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--global", dest="user", action="store_true", help="Use the user skills directory")
    scope.add_argument("--gemini", action="store_true", help="Use ~/.gemini/config/skills")
    args = parser.parse_args(argv)
    if args.gemini and args.provider != "antigravity":
        parser.error("--gemini is for Antigravity only")
    if args.provider in DOWNLOADS:
        if args.uninstall:
            parser.error("Remove uploaded skills or saved instructions in the host application.")
        if args.user:
            parser.error("--global is for local skill packs only")
        name = DOWNLOADS[args.provider]
        data = download(name)
        folder = Path.home() / "Downloads"
        folder.mkdir(exist_ok=True)
        path = Path(tempfile.mkdtemp(prefix="software-factory-", dir=folder)) / name
        path.write_bytes(data)
        print(f"{'Upload' if args.provider == 'chatgpt' else 'Attach or paste'} {path}")
        return
    if args.gemini:
        if (Path.home() / ".gemini").is_symlink():
            raise ValueError("Refusing a linked Gemini directory.")
        dest = Path.home() / ".gemini/config/skills"
    else:
        base = Path.home() if args.user else Path.cwd()
        if args.uninstall and not args.user and base.samefile(Path.home()):
            raise ValueError("Run from the project root or choose --global for the user installation.")
        folder = ".claude" if args.provider == "claude-code" else ".agents"
        dest = base / folder / "skills"
    manage_pack(dest, uninstall=args.uninstall)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Software Factory could not finish. {error}") from None
