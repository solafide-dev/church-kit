# Agent tasks

When a step needs an AI, ChurchKit doesn't start a conversation. It writes an **agent task**: one small piece of work, with exact instructions and an answer to fill in. Every tool uses the
same kind.

## From the task to the answer

```mermaid
sequenceDiagram
  participant K as ChurchKit
  participant A as The agent
  K->>K: Writes the folder 4f2a
  K->>A: Do agent task 4f2a. Start with task.md
  A->>A: Follows the steps
  A->>A: Fills in answer.json
  A->>K: churchkit flow answer 4f2a
  K->>K: Checks the form of the answer
  alt Something is missing
    K->>A: What's wrong, and how to fix it
  else It fits
    K->>K: Looks at what was really done
    K->>A: Your next task, or what happens now
  end
```

## The folder

`work/agent-tasks/4f2a/`

| File | What's in it |
| --- | --- |
| `task.md` | What to do, step by step |
| Files like `description.txt` | Anything long that has to be used exactly |
| `answer.json` | The answer, with every field there and still empty |
| `status.json` | Where the task stands |

Here's a task from the tool that posts, for a church that uses YouTube in a browser:

```text
AGENT TASK 4f2a
Post one video on YouTube.

Work in the browser that is signed in to the channel "Grace Church".
Use the words below exactly. Don't improve or shorten them.

 1. Open https://studio.youtube.com
    You see the name "Grace Church" at the top left.
    If you see another name, stop and go to "If you can't finish".
 2. Click "Create", then "Upload videos".
 3. Choose this file:
    /home/agent/church/work/2026-03-08-the-good-shepherd/video.mp4
 4. In "Title", delete what's there and type:
    The Good Shepherd | John 10:1-18
 5. In "Description", paste everything in this file:
    /home/agent/church/work/agent-tasks/4f2a/description.txt
 6. ...
11. Click "Publish". You see "Video published" and a link. Copy the link.

WHEN YOU'RE DONE
Open /home/agent/church/work/agent-tasks/4f2a/answer.json
  - "result": write done
  - "link": paste the link
Then run:  churchkit flow answer 4f2a

IF YOU CAN'T FINISH
  - "result": write failed
  - "stopped_by": write signed out, refused, or something else
  - "why": write which step you were on and what you saw
Then run:  churchkit flow answer 4f2a

If the steps above didn't match the website, add a note to
/home/agent/church/resources/youtube-browser/notes.md so it goes better next time.
Only write about the website. Don't write about this video.
```

And the answer that's waiting to be filled in:

```json
{
  "task": "4f2a",
  "result": "",
  "link": "",
  "stopped_by": "",
  "why": ""
}
```

What every task has in common:

- **It stands on its own.** An agent that has never seen this church can do it from the folder alone.
- **Every path is written out in full,** and each step says what the agent should see.
- **Short text is in the task. Long text has a file of its own,** so nothing gets retyped.
- **There's one way to finish and one way to say it didn't work.** Both use the same command.
- **It says nothing about the rest of the flow.** The agent doesn't need to know, and it can't get ahead of itself.

The tool brings the steps and the fields. ChurchKit makes the rest, the same way every time.

## Checking the answer

There are two checks, and they're different.

**First, the form.** Is `result` filled in? Is the link a link? Does the summary have the right length? If not, the agent gets the same task back with what's wrong, in plain words. After three answers that don't
fit, the task has failed, and the admin hears why.

**Then, what was really done.** The agent says that the video is up. ChurchKit looks:

| What it finds | What happens |
| --- | --- |
| **Right.** The video is there with the right title and description | The step is done |
| **Wrong.** The title is cut off | The agent gets one new task to correct exactly that. If it's still wrong, the step has failed |
| **Couldn't look.** The place doesn't let ChurchKit see it | The step is done, and it says that nobody could check. It's never counted as right |

Work that's only words, like a summary, can't be looked up anywhere. That's what approvals are for.

If the agent was signed out, the step hasn't failed. ChurchKit marks the connection as broken, and the video waits in [the outbox](the-outbox.md).

## Where a task can be

| State | What it means |
| --- | --- |
| `open` | It's written and nobody has it |
| `taken` | The agent or a helper has it, since when, and for how long it may. Nobody else gets it |
| `done` | The answer fits, and it was used |
| `failed` | It couldn't be done, or the answer didn't fit three times |
| `withdrawn` | What it was based on changed. An answer isn't used, and a new task takes its place |

**If the agent disappears partway,** ChurchKit can't see that. It only sees that there's no answer. So each task has a time limit that the tool sets. An agent that runs `churchkit flow continue` before then gets the task it already had.

After that, the task is `withdrawn`, and a new one with a new code takes its place. If the task was to send something, ChurchKit first looks whether it's there. Only when it isn't does anyone get a new task.

**An answer can come late.** The code says which task it belongs to, so it still counts the next day or in another chat, as long as the task wasn't withdrawn.

**An answer to a withdrawn task** isn't used. But if it says that something was sent, ChurchKit looks, because it may really be there. If the old version is up, it's corrected, and the admin hears about it.

## Runbooks and notes

A task on a website is written from a **runbook** that comes with the provider: how to post on YouTube, step by step. ChurchKit puts in the real title, the real paths and the real names.

Websites change. So the agent can keep **notes** for each provider about how the website works. They come with the next task for that website. Notes are only about the process, never about
what was posted, and they never replace the runbook's rules about what to use and where to stop.

## Helpers

A helper can do an agent task instead of the agent. It's an AI that ChurchKit starts for one task: a model's API, an AI on the command line, or a second worker of the church's own agent.

```mermaid
flowchart TD
  task["An agent task is ready"]
  allowed{"Did the church give this<br>kind of task to a helper?"}
  can{"Can the helper<br>do it?"}
  helper["The helper does it<br>in the background"]
  agent["The agent does it"]

  task --> allowed
  allowed -->|no| agent
  allowed -->|yes| can
  can -->|no| agent
  can -->|yes| helper
  helper -->|it failed| agent
```

- **The church decides** which kinds of tasks go to a helper, like writing summaries. Before one is turned on, ChurchKit says what it costs and where the church's words go.
- **It gets the same folder,** and its answer goes through the same checks.
- **It never talks to people,** and it never carries on with the flow.
- **What it can do is different for each one.** Every agent task says what it takes: only thinking, using files, or using a browser. A helper says which of those it can do. A model's API can only think. An AI on the command line can use files,
  and some can use a browser.

[Background work](background-work.md#helpers) explains how ChurchKit starts one and keeps track of it.

## What isn't an agent task

Things people ask for in a chat. The agent answers those the way it always does, using ChurchKit's tools when it needs one.
