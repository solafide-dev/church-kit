#!/bin/sh
# sh $GIVEN/newer-kit.sh, in a church with `git`: makes ../kit.git, a repository of the kit with two versions in it, the one that is here and
# one that is newer. The newer one has a made-up entry in CHANGELOG.md, another first line in AGENTS.md, a new guide, one skill less and one more,
# another custom/README.md and another design/design.toml. config/github.toml then names it as `upstream`. Its working folder stays in $TMPDIR, which goes with the page.
set -e
church=$PWD
work=$(mktemp -d)
git archive HEAD -- . ':!data' ':!church.toml' ':!agent/kit-version' ':!custom/pieces' ':!custom/tasks' ':!custom/tools' ':(exclude,glob)flows/*.toml' | tar x -C "$work"
cd "$work"
now=$(sed -n 's/^version = "\(.*\)"/\1/p' pyproject.toml | head -1)
next=${now%.*}.$((${now##*.} + 1))
git init -q
git add -A
git commit -qm "ChurchKit $now"
git tag "v$now"
sed -i "s/^version = \"$now\"/version = \"$next\"/" pyproject.toml
python3 - "$next" <<'END'
import sys
from pathlib import Path
page = Path("CHANGELOG.md")
text = page.read_text(encoding="utf-8")
at = text.index("\n## ") + 1
page.write_text(f"{text[:at]}## {sys.argv[1]}: a made-up version (January 2027)\n\n### What a church has to do\n\nNothing.\n\n### For the church's agent\n\n"
                f"1. **Look at the new guide,** `docs/made-up.md`.\n\n{text[at:]}", encoding="utf-8")
END
sed -i '1s/.*/# AGENTS.md, as the newer version has it/' AGENTS.md
echo "# A made-up guide" > docs/made-up.md
echo "One line more." >> custom/README.md
echo "# One line more." >> design/design.toml
first=$(ls .agents/skills | head -1)
git mv ".agents/skills/$first" .agents/skills/made-up
printf -- '---\nname: made-up\ndescription: "Use when something made up is wanted."\n---\n\n# Made up\n' > .agents/skills/made-up/SKILL.md
git add -A
git commit -qm "ChurchKit $next"
git tag "v$next"
git clone -q --bare . "$church/../kit.git"
cd "$church"
mkdir -p config
echo 'upstream = "../kit.git"' >> config/github.toml
