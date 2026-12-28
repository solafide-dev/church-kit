
from PIL import Image
def run(job):
    file = job.folder / "slide.png"
    n = sum(map(ord, str(sorted((k, str(v)) for k, v in job.needs.items()))))
    Image.new("RGB", (64, 36), (n % 256, n // 256 % 256, 90)).save(file)
    job.log("slide for " + job.needs["title"])
    return {"picture": {"file": str(file)}}
