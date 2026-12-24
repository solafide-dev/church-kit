"""Taking in a recording: two recordings are told apart by what is in them, never by
the name they arrive with."""

from conftest import file, needs_ffmpeg  # noqa: F401  (the probe is replaced here)

FLOW = '''title = "From a file"

[steps.take]
tool = "take-in"
'''


def set_up(church, monkeypatch):
    lengths = {}
    monkeypatch.setattr(church.media, "probe", lambda path: {"kind": "audio", "duration": lengths.get(path.read_bytes(), 1500.0)})
    church.flow("file", FLOW)
    return lengths


def hand(church, capsys, folder, data, *more):
    folder.mkdir(parents=True, exist_ok=True)
    file = folder / "sermon.mp3"
    file.write_bytes(data)
    return church.kit("start", "file", "--file", str(file), *more, capsys=capsys)


def test_a_second_recording_with_the_same_name_begins_a_sermon_of_its_own(church, capsys, monkeypatch, tmp_path):
    lengths = set_up(church, monkeypatch)
    lengths.update({b"first week": 1500.0, b"second week": 699.0})
    code, said = hand(church, capsys, tmp_path / "a", b"first week", "--date", "2026-11-22")
    assert code == 0 and "1 new" in said, said
    first = church.records.every()[0]
    assert file(first, "recording")["fingerprint"].startswith("sha256:")

    code, said = hand(church, capsys, tmp_path / "b", b"second week", "--date", "2026-12-06")
    assert code == 0 and "1 new, 0 updated" in said, said
    by_date = {r["date"]: r for r in church.records.every()}
    assert set(by_date) == {"2026-11-22", "2026-12-06"}
    assert file(by_date["2026-11-22"], "recording")["duration"] == 1500.0  # last week's is untouched
    assert file(by_date["2026-12-06"], "recording")["duration"] == 699.0
    code, said = church.kit("check", capsys=capsys)
    assert "recorded twice" not in said


def test_the_same_recording_again_updates_its_sermon_and_says_what_changed(church, capsys, monkeypatch, tmp_path):
    set_up(church, monkeypatch)
    hand(church, capsys, tmp_path / "a", b"one recording", "--date", "2026-11-22")
    code, said = hand(church, capsys, tmp_path / "b", b"one recording", "--date", "2026-11-22", "--title", "Grace Alone")
    assert code == 0 and "0 new, 1 updated" in said and "(changed: title)" in said, said
    assert len(church.records.every()) == 1


def test_a_record_from_before_fingerprints_is_matched_by_name_and_length(church, capsys, monkeypatch, tmp_path):
    lengths = set_up(church, monkeypatch)
    lengths.update({b"old": 1500.0, b"new": 699.0})
    church.sermon("2026-11-22-sermon", recording={"file": "sermon.mp3", "original": "sermon.mp3", "kind": "audio", "duration": 1500.0},
                  date="2026-11-22", flow="file")
    code, said = hand(church, capsys, tmp_path / "a", b"new", "--date", "2026-12-06")
    assert "1 new" in said, said  # another length: another recording
    code, said = hand(church, capsys, tmp_path / "b", b"old")
    assert "0 new" in said, said  # the same name and length: the same one


def test_a_kept_copy_keeps_the_fingerprint_of_the_recording_as_it_arrived(church):
    record = church.sermon()
    church.records.put(record, "recording", {"file": "a.mp3", "original": "a.mp3", "kind": "audio",
                                             "fingerprint": "sha256:" + "0" * 64}, by="tool", tool="take-in")
    church.records.put(record, "recording", {"file": "leveled.mp3", "kind": "audio"}, by="tool", tool="level-audio", change=True)
    assert file(record, "recording")["fingerprint"] == "sha256:" + "0" * 64 and file(record, "recording")["file"] == "leveled.mp3"
