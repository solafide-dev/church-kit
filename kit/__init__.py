"""ChurchKit: one church's data, and the tasks, tools and flows that work on it.

Paths only, and what the programs the kit uses may not send, and may not take. Everything else asks for
them from here, and nothing of the kit runs before this does.
"""

import os
from pathlib import Path

# What the libraries and programs the kit uses would send of their own accord, turned off.
# It is set here, before any of them is loaded, and in the environment, so that a program
# the kit starts has it too. What a church has set itself stands.
QUIET = {
    "ORT_DISABLE_TELEMETRY": "1",  # onnxruntime, which finds the speech in a recording: usage events to Microsoft
    "HF_HUB_DISABLE_TELEMETRY": "1",  # huggingface_hub, which downloads the Whisper model: usage data, and which agent runs it
    "DENO_NO_UPDATE_CHECK": "1",  # deno, which yt-dlp runs for YouTube: a look for a newer deno
}
# Two of them open a thread for every processor as they begin, and end the kit where a machine or a container
# has none left to give: Typst for good, and numpy as if somebody had stopped it. Neither is faster for them here.
FEW_THREADS = {
    "RAYON_NUM_THREADS": "1",  # typst, which draws cards, slides and bulletins
    "OPENBLAS_NUM_THREADS": "1",  # numpy
}
for _name, _value in {**QUIET, **FEW_THREADS}.items():
    os.environ.setdefault(_name, _value)

# The copy of the kit this code is in: contracts/, tools/ and the code itself.
KIT = Path(__file__).resolve().parent.parent

# One church's folder: church.toml, config/, flows/, data/ and the rest. The kit sits in
# the same folder in a church's own repository. KIT_HOME points at another church's
# folder instead, so several churches can be tried from one copy of the kit.
ROOT = Path(os.environ.get("KIT_HOME") or KIT).resolve()

DATA = ROOT / "data"
SERMON_DIR = DATA / "sermons"
TRANSCRIPT_DIR = DATA / "transcripts"
PICTURE_DIR = DATA / "pictures"
CONFIG = ROOT / "config"
RESOURCES = ROOT / "resources"
FLOWS = ROOT / "flows"
WORK = ROOT / "work"  # recordings and working files; never committed
DIST = ROOT / "dist"

CONTRACTS = KIT / "contracts"

# What this church has made for itself, in the kit's own formats: pieces, tasks, tools,
# and checks. Each is called by its name with CUSTOM_PREFIX in front, so it can
# never be mistaken for the kit's, and an update of the kit never touches the folder.
CUSTOM = ROOT / "custom"
CUSTOM_PREFIX = "custom-"

# The data format this code reads and writes. data/kit.json records it.
FORMAT = 3


def tool_folders() -> list[tuple[Path, str]]:
    """Where tools are looked for, each with what goes in front of its tools' names: the
    kit's own, then the church's in custom/tools/."""
    return [(KIT / "tools", ""), (CUSTOM / "tools", CUSTOM_PREFIX)]
