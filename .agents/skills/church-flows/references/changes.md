# How a change to a flow is written

Make each in the copy in `work/`, never in the flow itself before the yes. `docs/your-own-flow.md` explains each with an example.

| They want | In the copy |
| --- | --- |
| A step gone | Delete its `[steps.NAME]` table, and take NAME out of every `after`. After the yes: `uv run kit flows tidy FLOW` |
| A place gone | Its step, its name in `places` of the step that writes the posts, and its name in every `pause`, `note`, `about` and `title`. The settings that `uv run kit place` listed change with it |
| A place more | A step like the one beside it: `tool = "post"`, `with = { place = "NAME" }`, and an `after` with the pause and what it posts. Its name in `places`. Is it connected? `uv run kit provider NAME` |
| To be asked first | A step with no tool: `pause = "Can this go out like this?"`, worded to the person who gets it. Its name in the `after` of every step that has to wait. What is meant for you goes in `note` |
| Not to be asked | Take the pause out of every `after`, and then its table. Say plainly what would now go out with nobody asked |
| A step to wait for something | `needs = ["passage"]`, or `after = ["STEP"]` |
| To be asked for something else at the start | `ask = ["title", "passage", "speaker"]`, at the top |
| Another tool for the same step | `uv run kit tasks` lists which can do it. Change `tool` |
| A tool to do it differently | `with = { ... }` on the step, or `config/TOOL.toml` for everywhere. `uv run kit tool TOOL` lists its settings |

- **Never rename a step.** The kit would do it again for sermons that are under way.
- **Keep the notes** in a flow that are still true. Somebody wrote them for a reason.
- **Sermons under way** go on with the new version. Finished ones stay finished.
