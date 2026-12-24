
def run(job):
    file = job.work / "video.mp4"
    file.write_text(job.needs["recording"]["file"])
    return {"video": {"file": str(file)}}
