# Tapita skills

Skills for Claude Code, shared with the Tapita team. Today there is one:

- **CS feature guide** (`/tapita:cs-feature-guide`): writes an internal guide for the CS team about a newly released feature in SEO & Speed, AI Blog or Google Feed. It asks you why the feature exists, reads the released code for the facts (plans, costs, error messages, limits), takes annotated screenshots on the test store, and publishes a Google Doc.

## What you need (ask for all of it at once)

| Need | Why | Who gives it |
|---|---|---|
| **Claude Code** with a paid Claude account | The skill runs in Claude Code (terminal, desktop app or IDE), not in the claude.ai chat | Whoever manages Claude seats |
| **GitHub account** with read access to this repo | To install and update the skill | The PM who owns this repo |
| Read access to the code of the apps you write about. Tapita SEO apps: **TapitaCommerce/alitonia-express**, **blog-builder**, **gmad**. Groupify: your apps' repos | The guide's facts come from the released code | The tech lead / GitHub org admin |
| **Google Drive** and **Google Docs** connectors turned on at claude.ai → Settings → Connectors (signed in with your work Google account) | The guide is published as a Google Doc in your Drive. Optional: without them you get Word files to drag into Drive yourself | You (self-serve) |
| **Claude in Chrome** extension, signed in to Shopify admin with staff access to the **domtest1** store | For screenshots. Optional: without it you get a guide with no screenshots | Extension: you. Store access: the PM / PO |
| **Python 3** with `python-docx` and `pillow` | Builds the document and annotates screenshots | Claude installs these for you |

## Install

Open Claude Code and paste this:

> Install the Tapita skills from https://github.com/enchantmenttable/tapita-skills. It's a plugin marketplace: add it with `/plugin marketplace add enchantmenttable/tapita-skills`, then install `tapita@tapita-skills`. Then check the setup from the README's "What you need" table: clone the three TapitaCommerce code repos into `~/code/tapita/`, install `python-docx` and `pillow`, and tell me which connectors or accesses are still missing.

Or do it yourself:

```
/plugin marketplace add enchantmenttable/tapita-skills
/plugin install tapita@tapita-skills
```

Restart Claude Code after installing. If adding the marketplace fails with an auth error, run `gh auth login` in a terminal first (the repo is private).

## Use it

Type `/tapita:cs-feature-guide`, optionally followed by an app or a feature:

- `/tapita:cs-feature-guide` → lists recent releases across all three apps; you pick one.
- `/tapita:cs-feature-guide seo` (or `blog`, `feed`) → recent releases of that app only.
- `/tapita:cs-feature-guide shipping policy sync` → goes straight to that feature.

Or just ask: "write a CS guide for the new shipping policy feature".

Then:

1. **Answer three questions** about why the feature exists: the merchant problem, who has it, any evidence. One line each is fine. "I don't know" is fine too; Claude looks for the team's stated reason and flags it for you.
2. **Say yes or no to screenshots.** Claude opens its own Chrome tab on domtest1. It never clicks Save, Publish or approves anything.
3. **Get the result:** a Google Doc named `CS guide - <feature>` in your Drive, with an **English** tab and a **Tiếng Việt** tab (screenshots are in the English tab), plus a short checklist in chat of what Claude couldn't confirm and who to ask.

If the feature isn't on the live app yet, Claude says so and stops unless you tell it to go on.

## Update

```
/plugin marketplace update tapita-skills
```

Then restart Claude Code.

## For maintainers

- The skill lives in `plugins/tapita/skills/cs-feature-guide/` (`SKILL.md` plus scripts). Add new skills as new folders under `plugins/tapita/skills/`.
- Bump `version` in `plugins/tapita/.claude-plugin/plugin.json` when you change anything, so installs pick it up.
- Check before pushing: `claude plugin validate .`
