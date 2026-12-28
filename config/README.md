# config/

This church's settings, one file for each tool or provider that the church sets
differently from its defaults:

- **A tool's:** `config/<tool>.toml`. A tool the church made for itself is called with
  `custom-` in front, so its file is `config/custom-<name>.toml`.
- **A provider's:** `config/<provider>.toml`, such as `config/youtube.toml` or
  `config/drive.toml`. It holds the way in the church chose (`way`), any ways to fall
  back on (`fallback`), the provider's own settings (such as the playlist or feed
  sermons are brought in from), and under `[setup]` what only a person can vouch for.
- **The website's:** `config/make-website.toml`.
- **Telling and asking the church:** `config/notify.toml`, and who may ask the agent for
  what, `config/requests.toml`.
- **Who may do what, and where the church's list of people is:** `config/who-may.toml` and `config/people.toml`
  (`docs/people.md`).
- **Whether the agent may post reports to the people who make ChurchKit:** `config/reports.toml` (`docs/reports.md`).
- **Where each kind of thing is kept:** `config/data.toml`, for a church that keeps its orders of service, say, on one
  machine and not in the repository.

A file named `config/<tool>.prompt.md` is a prompt of the church's own for a tool an
agent does, used in place of the tool's. Most churches have none.

A tool ships with defaults that suit most churches. A file here holds only what this
church sets differently, and what a tool or a provider had to ask the church (a podcast
feed's address, how the church's posts should sound). A tool with no file here runs on its
defaults.

**Which provider each step goes through** follows one rule: the tool's `provider` setting
when it is given (in the step's `with`, or the tool's file here), and otherwise the
provider named like the step's place, or the only provider that offers what the tool
needs. A thinking tool's `answered_by` names the provider that answers for it: `agent`,
the church's own agent, unless it says otherwise.
`uv run kit providers` prints which provider does each thing, and why
(`docs/providers-and-ways-in.md`).

- `uv run kit tools` lists every tool and whether it is set up.
- `uv run kit tool NAME` shows one tool's settings, what each means, where the value in
  force came from, and what set-up is still to do.
- `uv run kit providers` and `uv run kit provider NAME` do the same for providers.
- `docs/settings.md` explains this folder and `church.toml`.

What is saved here stays in the repository's history. Never write a password, a key, a sign-in
code, an email address, a phone number, a private link, or the address or id of a
private file or folder in these files. Name a folder in words. Keys go in `.env` (which
is never saved), in the machine's own environment, or in the agent's own secure store.
