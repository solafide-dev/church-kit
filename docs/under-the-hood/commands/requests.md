# `churchkit requests`

What the church's people may ask the agent for, and what the agent then does.

Reach for it when a message comes from anybody but the owner, before acting on it. For one person and one thing, `churchkit may` gives a yes or a no. It has nothing to do with questions the agent asks.

Afterwards the agent knows the rules. Whether this person falls under one is left to it, or to `churchkit may`.

The code is `notify.requests_text`, called by `cli.cmd_requests`. It takes no options, writes nothing, and ends with 0.

## Two places, one list

<!-- church: elders -->
```console
$ churchkit requests
Who may ask the agent for what. Anyone else, and anything else, is told to the owner and not done.

- everyone's yes is needed: every elder: change the statement of faith. Then: prepare it, ask the owner, and do it on a yes. It is put to them with: churchkit run "change the statement of faith" --about "what it is, whole"
- any elder: change the wording on the website. Then: prepare it, ask the owner, and do it on a yes.
- any elder, or any office: print more copies. Then: do it, and tell the owner afterwards.

That puts something to them for a yes or a no. To ask one of them what they think or saw: churchkit ask --to WHO "..."

Somebody is one of these when they are written down with that title and wrote by a way of theirs: churchkit may "..." --by WHO --way WAY

Never, whatever rule it seems to fit: change who may ask, send anything private, spend money, delete anything.
```

These are the lines of `config/who-may.toml` that are sentences of the church's own (`who_may.Table`, `then` and `asked`). The kit's own actions, such as `change_flows`, are not in the list.

The other place is `config/requests.toml`, with `who`, `about`, `then` and `through` as words:

```console
$ printf '[[may_ask]]\nwho = "a deacon"\nabout = "a new date for the picnic"\nthen = "do"\nthrough = "email"\n' > config/requests.toml
$ churchkit requests | grep -c deacon
0
[exit 1]
$ churchkit agree | sed -n '3,5p'
1. Who may ask the agent for what
   - may_ask: [{"who": "a deacon", "about": "a new date for the picnic", "then": "do", "through": "email"}] is new.
   whose yes: Ada Vale (chat)
$ churchkit agree --by ada-vale --way chat --words "Yes, the deacons may move the picnic."
agreed to by Ada Vale, by chat: who may ask the agent for what. It counts from now on
next: say hello to John Carter, to see that muse-network and email reaches them: churchkit people hello john-carter
next: say hello to Paul Reed, to see that email reaches them: churchkit people hello paul-reed
next: say hello to Tom Hale, to see that email reaches them: churchkit people hello tom-hale
$ churchkit requests | grep deacon
- a deacon (asked through email): a new date for the picnic. Then: do it, and tell the owner afterwards.
$ churchkit may "a new date for the picnic"
config/who-may.toml has no line for 'a new date for the picnic'. It has: approve, approve_design, correct, settle, change_flows, change_settings, change_people, change_this, 'change the statement of faith', 'change the wording on the website', 'print more copies'. What nobody is named for is told to the owner, and not done.
[exit 1]
```

Until an admin had said yes, the new rule was not in the list, and the list did not say that one waits. And `churchkit may` knows nothing of a rule in this file: "a deacon" is words here, and nobody is looked up by it.

## With no rules

<!-- church: small -->
```console
$ churchkit requests
This church has no rules for requests, so only the person it set the agent up with may ask for anything.
A rule is a line in config/who-may.toml: "change the wording on the website" = { title = "elder", then = "propose" }
("propose": to the owner first; or "do"). A church that has written down nobody writes it in config/requests.toml, under
[[may_ask]]: who (what they are: "an elder"), about (what they may ask for), then.
```

## What the agent is told next

To check a person with `churchkit may`, and for a sentence that takes several, to put it to them with `churchkit run`. The line about `churchkit may` is left out where the table has no sentence of its own, so with `config/requests.toml` alone the agent is not told how to know that somebody is "a deacon". There is no command for it.

"Never, whatever rule it seems to fit" is a sentence for the agent. No code holds back a request to spend, delete or send something private.

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| The rules shown are those agreed to (`agreed.requests`, `agreed.table`) | To do nothing for anybody else, and to tell the owner | Whether something was done without a rule |
| | Never to change who may ask, send something private, spend, or delete, on a request | All four |
| `then` is `propose` or `do` (`notify.problems`, `who_may.table`, in `churchkit check`) | With `propose`, to ask the owner first | That it was asked. Nothing is kept of a request or of what became of it |

**Belongs with:** `churchkit may`, `churchkit run`, `churchkit tell`; [Who may ask for what](../who-may-ask-for-what.md).
