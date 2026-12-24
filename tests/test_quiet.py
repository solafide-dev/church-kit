"""What the libraries and programs the kit uses would send by themselves is turned off, early and for every church."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

KIT = Path(__file__).resolve().parent.parent
NAMES = ["ORT_DISABLE_TELEMETRY", "HF_HUB_DISABLE_TELEMETRY", "DENO_NO_UPDATE_CHECK"]
CHILD = f"import json, os; print(json.dumps({{n: os.environ.get(n) for n in {NAMES}}}))"
LOOK = f"import sys, subprocess, kit; assert 'onnxruntime' not in sys.modules; subprocess.run([sys.executable, '-c', {CHILD!r}], check=True)"


def _in_a_program_the_kit_starts(**own) -> dict:
    env = {**{k: v for k, v in os.environ.items() if k not in NAMES}, "PYTHONPATH": str(KIT), **own}
    return json.loads(subprocess.run([sys.executable, "-c", LOOK], env=env, capture_output=True, text=True, check=True).stdout)


def test_nothing_is_reported_and_a_program_the_kit_starts_has_it_too():
    assert _in_a_program_the_kit_starts() == dict.fromkeys(NAMES, "1")


def test_what_a_church_has_set_itself_stands():
    assert _in_a_program_the_kit_starts(ORT_DISABLE_TELEMETRY="0") == {**dict.fromkeys(NAMES, "1"), "ORT_DISABLE_TELEMETRY": "0"}


@pytest.mark.skipif(importlib.util.find_spec("onnxruntime") is None, reason="needs the transcribe extra")
def test_the_library_still_reads_the_name_the_kit_sets():
    """A newer onnxruntime that sends, and has another name for the switch, is noticed here."""
    folder = Path(importlib.util.find_spec("onnxruntime").origin).parent / "capi"
    for library in [f for f in folder.iterdir() if f.stat().st_size > 1_000_000 and ".so" in f.name]:
        held = library.read_bytes()
        assert b"events.data.microsoft.com" not in held or b"ORT_DISABLE_TELEMETRY" in held, library.name
