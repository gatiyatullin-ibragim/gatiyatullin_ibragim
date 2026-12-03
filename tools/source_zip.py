"""Source archive for email submission: out/02_Source.zip.

Mail services (Gmail) reject archives that contain scripts, so the archive holds the tracked source files with
every script and server/CI config renamed to *.txt (main.js → main.js.txt, build.py → build.py.txt, …).
Git files (.git/, .gitignore) and build output are left out. The repository link is the full, runnable source.
Usage: python3 tools/source_zip.py
"""
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "02_Source.zip"
RENAME = (".js", ".mjs", ".py", ".sh", ".bat", ".cmd", ".ps1", ".yml", ".yaml", ".htaccess")
SKIP = (".gitignore", ".gitattributes")
REPO = "https://github.com/gatiyatullin-ibragim/gatiyatullin_ibragim"

NOTE = f"""02_Source — Gatiyatullin Ibragim — Software Engineering TSIS #01

Full source repository (runnable, with history and tag v1.0.0): {REPO}

This archive is a copy of the repository for email. Mail services block archives with scripts, so:
- every script and configuration file has ".txt" added to its name
  (for example assets/js/main.js -> assets/js/main.js.txt, tools/build.py -> tools/build.py.txt);
- hidden names lose their leading dot (.github/ -> github/, .htaccess -> htaccess.txt);
- the Git folder and .gitignore are not included.
To run the site from this copy, restore those names and follow README.md (python3 tools/build.py).

Renamed files:
"""


def main() -> None:
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    renamed = []
    OUT.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            name = Path(f).name
            if name in SKIP or f.startswith(".git/"):
                continue
            arc = f + ".txt" if name.endswith(RENAME) else f
            # no hidden files in the archive: .github/ -> github/, .htaccess -> htaccess
            arc = "/".join(part.lstrip(".") if part.startswith(".") else part for part in arc.split("/"))
            if arc != f:
                renamed.append(f"  {f} -> {arc}")
            z.write(ROOT / f, "02_Source/" + arc)
        z.writestr("02_Source/ABOUT_THIS_ARCHIVE.txt", NOTE + "\n".join(renamed) + "\n")
    print(f"{OUT.relative_to(ROOT)}: {len(files)} tracked files, {len(renamed)} renamed to .txt")


if __name__ == "__main__":
    main()
