# Keys and sign-ins

Where the kit looks for a key, how it is put on a request, and what keeps it out of the repository and out of a message.

## Where a key is found

`settings.secret` is the one place that reads a key. It takes the first of these that has it:

1. the environment of the process,
2. `.env` in the church's folder,
3. `.env` in the folder of the kit's code. At a church that is the same folder; it is another one only with `KIT_HOME`.

`credentials.authorise` puts it on a request. If no key is found and `credential` is set in the provider's settings, it asks an agent's own secure store. The kit knows one such store, by the folder in `credentials.STORE_HELPER`. The store puts the key on the request itself, and
the kit never sees it.

```mermaid
flowchart TD
  A[a request] --> B{key here?}
  B -- yes --> C[put on by<br>the kit]
  B -- no --> D{credential<br>named?}
  D -- no --> X[stops, says<br>which key]
  D -- yes --> E{store here?}
  E -- no --> X
  E -- yes --> F[put on by<br>the store]
```

<!-- church: outside, git -->
```console
$ sed -i 's/git-push/token/' config/github.toml
$ sed -i '1a repository = "grace-chapel/church-kit"' config/github.toml
$ churchkit provider github --check
token (the way chosen): FAILED
  There is no token. Set GITHUB_TOKEN in this machine's .env or environment (docs/saving.md says how to make one), or, on an agent with a secure store of its own, name the stored token as 'credential' in config/github.toml.
[exit 1]
$ sed -i '1a credential = "custom.github"' config/github.toml
$ churchkit provider github --check
token (the way chosen): FAILED
  This machine has no GITHUB_TOKEN, and the 'credential' in config/github.toml ('custom.github') is a key in the secure store of an agent that has one, which this machine does not have. On this machine, put the key in .env as GITHUB_TOKEN (or in the environment). Leave config/github.toml as it is: it is right for that agent.
[exit 1]
```

## The keys there are

| Name | Opens | Used by | From the store too |
| --- | --- | --- | --- |
| `GITHUB_TOKEN` | the church's repository | `github`, the way `token` | yes |
| `WEBSITE_TOKEN`, else `GITHUB_TOKEN` | the website's repository | `github-pages`, the way `token` | no |
| `WEBSITE_DEPLOY_KEY` | the website's repository | `github-pages`, the way `key` | no |
| `CHURCH_WEBSITE_KEY` | the church's own website's repository | `church-website`, the way `key` | no |
| `CHURCH_WEBSITE_HOOK` | starting a build at a host | `church-website`, the way `hook` | no |
| `FACEBOOK_PAGE_TOKEN` | the Page | `facebook`, the way `token` | yes |
| `DRIVE_SCRIPT_URL` | two folders in Drive | `drive`, the way `apps-script` | no |
| `GEMINI_API_KEY` | the model | `gemini`, the way `key` | yes |

`FOLDER_PATH` is read in the same way, and is no key. Every other sign-in is a browser or a connection of the agent's own. The kit has no part in those: it can neither see whether one is still good, nor renew it.

## What keeps a key in

- **On the wire.** Requests to GitHub and Facebook go through `web.NoRedirect`: an answer that leads elsewhere is not followed, so the key does not go there. Requests to Gemini and to Drive's script do follow one.
- **On a command line.** For the website, git asks a small script for the token, and the deploy key is a file with the mode 600 in a temporary folder that is deleted (`Place` in `providers/github-pages/provider.py`).
- **In a message.** An address with a password in it is shown without (`_told` in `providers/github/provider.py`). What the church's host answers to a hook is not repeated, since it may hold the address.
- **In the repository.** `.env` is in `.gitignore`. `check.PRIVATE` knows the forms of some keys, and what follows words such as "password", and `churchkit check` looks for them in six folders:

```console
$ mkdir -p custom/notes data/notes
$ echo "The password is hunter2hunter2" | tee custom/notes/a.md data/notes/a.md > /dev/null
$ churchkit check | grep password
error: custom/notes/a.md: line 1 has what looks like a password, key or sign-in code. This folder is saved to the church's repository, and stays in its history. Take it out and describe it in words ("the church mailbox", "the upload folder").
```

`data/`, `branding/` and `church.toml` are saved too, and are not looked at. There is a second and larger list of forms, `kit/keys.json`. It is used only for what goes into a report to the kit's makers, and not for a save.

## When a key runs out

Nothing watches a key's last day. The first sign is a step that fails. The provider's program then adds what it can tell from the answer: 401 "refused", 403 "may not do this", 404 "does not show this repository to the token". A read-only token passes GitHub's check, which prints
`can write: no` and still ends with 0.

The job for a repair sends the agent to `agent/setup.md` for how the key was made. That file is the agent's own. No code writes it, nor looks whether it is there.

## Who makes sure

| What the code makes sure of | What the kit only asks of the agent | What nobody checks |
| --- | --- | --- |
| A key is not sent on to another address, at GitHub and Facebook (`web.NoRedirect`) | Never to ask for a password or a code in the chat (each way's text) | What is typed in a chat |
| Known forms of keys in six folders stop a save (`check.check_private`) | To put a key in `.env`, and in no other file | Keys in `data/`, `branding/` and `church.toml` |
| A key is looked for before the step runs (`providers.lacking`) | To write in `agent/setup.md` how each was made | When a key runs out; how much more than needed it opens |
