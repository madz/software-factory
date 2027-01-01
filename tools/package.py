"""Build the three portable editions deterministically from an allowlist."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
ENTRY = "software-factory"
ROLES = ("factory-grill", "factory-design", "factory-plan", "factory-swarm",
         "factory-build", "factory-verify", "factory-proof", "factory-review",
         "factory-pr", "factory-merge")
SCRIPTS = ("board.html", "board.py", "check.py")  # Also listed in install.py.
REFERENCES = {
    "model selection procedure": "references/model-selection.md",
    "issue tracking procedure": "references/issue-tracking.md",
    "completion loop procedure": "references/completion-loop.md",
    "continuation procedure": "references/continuation.md",
}


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def body(skill):
    return skill.split("---\n", 2)[2].strip()


def archive(name, files):
    with ZipFile(DIST / name, "w") as bundle:
        for filename, content in sorted(files.items()):
            info = ZipInfo(filename, (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, content.encode("utf-8"))


def main():
    DIST.mkdir(exist_ok=True)
    legal = {name: read(name) for name in ("LICENSE", "NOTICE.md", "SOURCES.md")}
    shared = {f"{ENTRY}/{name}": text for name, text in legal.items()}
    for path in REFERENCES.values():
        shared[f"{ENTRY}/{path}"] = read(f"skills/{ENTRY}/{path}")
    for name in SCRIPTS:
        shared[f"{ENTRY}/scripts/{name}"] = read(f"tools/{name}")
    pack = shared.copy()
    single = shared.copy()
    entry = read(f"skills/{ENTRY}/SKILL.md")
    pack[f"{ENTRY}/SKILL.md"] = entry
    portable = body(entry)
    for label, path in REFERENCES.items():
        portable = portable.replace(f"[{label}]({path})", f"{label} below")
    guide = [portable, *(shared[f"{ENTRY}/{path}"] for path in REFERENCES.values())]
    index = []
    for role in ROLES:
        text = read(f"skills/{role}/SKILL.md")
        pack[f"{role}/SKILL.md"] = text
        ref = f"references/{role}.md"
        index.append(f"- [{role}]({ref})")
        single[f"{ENTRY}/{ref}"] = body(text) + "\n"
        guide.append(f"# {role}\n\n{body(text)}")
    single[f"{ENTRY}/SKILL.md"] = entry + "\n## Local roles\n\n" + "\n".join(index) + "\n"
    archive("software-factory-pack.zip", pack)
    archive("software-factory.zip", single)
    guide.extend(["# License and credits", *legal.values()])
    (DIST / "software-factory.md").write_bytes(
        ("\n\n".join(text.strip() for text in guide) + "\n").encode("utf-8"))
    names = ("software-factory-pack.zip", "software-factory.zip", "software-factory.md")
    sums = "".join(f"{sha256((DIST / n).read_bytes()).hexdigest()}  {n}\n" for n in names)
    (DIST / "SHA256SUMS").write_bytes(sums.encode("ascii"))
    print(sums, end="")


if __name__ == "__main__":
    main()
