
def run(job):
    file = job.work / "leveled.mp3"
    file.write_bytes(b"level")
    return {"loudness": -16.0, "recording": {"file": str(file), "kind": "audio", "duration": 60.0}}
