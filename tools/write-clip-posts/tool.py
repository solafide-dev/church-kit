"""Give the writer what is said in the clip, and the details of its sermon."""

from __future__ import annotations

import json
from string import Template

from kit import clips, tools


def prepare(job) -> dict:
    settings, clip = job.settings, clips.material(job.record)
    own = []
    for place, rules in (settings.get("per_place") or {}).items():
        if place in settings["places"] and isinstance(rules, dict):
            said = [f"its voice: {rules['voice']}" for _ in [0] if rules.get("voice")]
            said += [f"its title pattern: `{rules['title']}`" for _ in [0] if rules.get("title")]
            if said:
                own.append(f"- `{place}`: " + "; ".join(said))
    values = {**settings, "places": ", ".join(settings["places"]), "church": clip["church"], "per_place": "\n".join(own) or "None. Every place follows what is above."}
    about = "\n".join(f"- {k.capitalize()}: {v}" for k, v in clip["sermon"].items() if k != "id")
    parts = [f"### The clip\n\n- Its own title: {clip['title']}\n- Length: {clip['length']:.0f} seconds", f"### The sermon it is from\n\n{about}",
             "### What is said in it\n\n" + " ".join(w[2] for w in clips.words(clip["phrases"] or []))]
    if job.needs.get("why"):
        parts.append(f"### Why it was chosen\n\n{job.needs['why']}")
    if job.needs.get("misheard"):
        parts.append("### What could be misheard\n\n" + "\n".join(f"- {m}" for m in job.needs["misheard"]))
    return {"instructions": Template(tools.prompt(job.tool)).safe_substitute(values), "material": "\n\n".join(parts)}


def finish(job, text: str) -> dict:
    """The answer, unless a title is longer than any place takes."""
    import re

    from kit.runner import Refused

    try:
        out = json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip()))
    except json.JSONDecodeError as err:
        raise Refused([f"the answer is not valid JSON ({err})."]) from None
    wording = out.get("wording") if isinstance(out, dict) else None
    long = [p for p, w in (wording or {}).items() if isinstance(w, dict) and len(w.get("title") or "") > 100] if isinstance(wording, dict) else []
    if long:
        raise Refused([f"the title for {p} is longer than 100 letters." for p in long])
    return out
