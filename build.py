"""Sync the README copy block and the uploadable skill ZIP. Python 3.8+."""
import argparse
import io
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAME = "jhpcn-2027-check"
ENTRY = f"{NAME}/SKILL.md"
SKILL = ROOT / ENTRY
README = ROOT / "README.md"
DIST = ROOT / f"{NAME}.zip"
START, END = "<!-- skill:start -->", "<!-- skill:end -->"


def build(check):
    content = SKILL.read_text(encoding="utf-8")
    ids = re.findall(r"^\| ([PC]\d\d) \|", content, re.MULTILINE)
    expected = [f"{group}{i:02}" for group, count in (("P", 8), ("C", 27))
                for i in range(1, count + 1)]
    if ids != expected or not content.startswith(f"---\nname: {NAME}\n"):
        raise SystemExit("Check the skill name and the list of 35 IDs.")
    if not content.rstrip().endswith("JHPCN 2027 チェック手順ここまで") or "```" in content:
        raise SystemExit("Check the skill ending or embedded code fences.")
    old = README.read_text(encoding="utf-8")
    if old.count(START) != 1 or old.count(END) != 1 or old.index(START) > old.index(END):
        raise SystemExit("Check the README copy-block markers.")
    new = (old.split(START)[0] + START + "\n```text\n" + content.rstrip()
           + "\n```\n" + END + old.split(END)[1])
    if check:
        if old != new or not DIST.is_file():
            raise SystemExit("Run python3 build.py to refresh distribution files.")
        with zipfile.ZipFile(DIST) as archive:
            if archive.namelist() != [ENTRY] or archive.read(ENTRY) != SKILL.read_bytes():
                raise SystemExit("Rebuild the skill ZIP.")
        print("Verified 35 checks, README and skill ZIP.")
        return
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        archive.writestr(zipfile.ZipInfo(ENTRY), SKILL.read_bytes(), zipfile.ZIP_DEFLATED)
    DIST.write_bytes(data.getvalue())
    README.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify without writing")
    build(parser.parse_args().check)
