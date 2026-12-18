---
name: cs-feature-guide
description: Write an internal CS guide for a newly released feature in one of Tapita's apps (SEO & Speed, AI Blog, Google Feed). Interviews the writer for the "why", reads the released code for facts, optionally takes annotated screenshots on the test store, and publishes a pageless Google Doc. Use when the user asks for a CS guide, internal guide, feature guide, or enablement doc for a feature.
argument-hint: "[seo | blog | feed | feature name]"
---

# CS feature guide

Output: one Google Doc per feature, written for the CS team, plus a short checklist in chat for the writer. The doc holds only what CS needs. Everything about how you checked it goes in the chat checklist, never in the doc.

## 0. Preflight (before anything else, one batch)

Check these and report every missing one in one message, with its fix from this list. Missing access (GitHub repos, Google account, Shopify store) is the writer's to request from the team. Don't start the guide until the code clones work. Google connectors and Chrome are optional: without Google, the writer gets Word files (see Publish); without Chrome, the guide has no screenshots.
- Code clones: `~/code/tapita/alitonia-express`, `~/code/tapita/blog-builder`, `~/code/tapita/gmad`. If a folder is missing, `git clone https://github.com/TapitaCommerce/<repo>.git ~/code/tapita/<repo>`. A 404 or auth error = the writer lacks read access to that repo.
- Google Drive and Google Docs connector tools are available (optional: if missing, publish falls back to Word files).
- `python3 -c "import docx, PIL"` succeeds. If not: `python3 -m pip install --user python-docx pillow`.
- Claude in Chrome tools are available (only needed for screenshots; needs a paid Claude plan).

## 1. Pick the feature and confirm it's released

- Code clones are in `~/code/tapita/` (see Preflight): `alitonia-express` = SEO & Speed, `blog-builder` = AI Blog, `gmad` = Google Feed. Read-only: `git fetch` first; read with `git show origin/main:<path>` and `git log origin/main`. Never `git checkout`, commit or push.
- Released = on `origin/main`. Check with `git branch -r --contains <commit>`. If it's only on `develop` or `staging-*`, tell the writer it isn't released and stop unless they say go on.
- Read the input:
  - **A feature in plain words** → go to the check above.
  - **Just an app** (`seo`/`speed` = SEO & Speed, `blog`/`ai blog`/`geo` = AI Blog, `feed`/`gmc`/`ads` = Google Feed) → list recent releases on main for that app only.
  - **Empty, vague, or not about a feature** → don't guess and don't comment on the text: list recent releases across all three apps.
- How to list: group the last ~3 weeks of commits on `origin/main` into features (skip fixes, logs, chores), then post the full list in chat: every feature in the window, newest first, numbered, one line each in plain language with its dates (first release, plus latest update if later: "Dec 7: Version History (updated Dec 10)"). End the turn with "Reply with a number." Don't use a picker (AskUserQuestion): it holds only 4 options and its dialog hides the chat list. If the app has no release in that window, say so with the date of its last commit on main.

## 2. Interview the writer for the "why"

Ask these three, one line each is enough:
1. What merchant problem does this solve?
2. Who has that problem?
3. Any evidence (cases, requests from Max/the team, competitors)?

If the writer doesn't know, find the team's own stated reason, in this order: the app's What's new / release popup copy in the code, then the PR or commit description. Write it in the doc as a plain statement. Put "why is unconfirmed, ask <code author or Max>" in the chat checklist, not in the doc.

## 3. Read the code for CS facts

Look for, and record with file paths in your notes (not in the doc):
- Where it lives in the app (page names, menu path) and the exact UI labels.
- Plan gating: search the page and route setup for plan/premium/lock checks. "No lock found" plus "visible on a Free store" = all plans.
- Costs: AI credit tables (e.g. `AI_USAGE` in AI Blog's `generateAIContent/index.js`). Commit messages can be wrong about "free": trust the table on main. In the doc, state the cost of every related action ("Export and import use 0 AI credits"), never of one alone: readers assume the one not mentioned costs credits.
- New Shopify permissions/scopes and their popup copy.
- Every user-facing error and warning message (exact text).
- Limits: what isn't synced/imported, size caps, conditions for it to take effect (switches, Save).

## 4. Screenshots (ask: include them? default yes)

- Chrome: Claude in Chrome extension, the writer's work browser (if more than one is connected, ask which), your own new tab. One `tabs_context_mcp`, then batch actions with `browser_batch`.
- Store: **domtest1** by default, in the **live** apps (released code): SEO & Speed = `admin.shopify.com/store/domtest1/apps/google-seo-schema-meta-data/...`, AI Blog = `.../apps/tapita-page-builder/...`, Google Feed = `.../apps/speedy-google-shopping-feed/...`. The test app (`maxtesgin2`) may redirect-loop; don't fight it.
- Ask about screenshots in one plain question that says what will happen, e.g.: "Should I add screenshots? I'll open the app in my own Chrome tab on our test store, domtest1, and capture the screen for each step. I won't change anything there. Want a different store instead? Name it." If you already know from the code that domtest1 can't show the feature (see below), say so in the same question and ask which store to use.
- Another store: use one when the feature can't be shown on domtest1, for example a paid-plan feature (domtest1 is on Free plans) or a Google Feed feature that needs a connected Google account (domtest1 has none, so Feed shows only the setup screen). Same addresses with the store name swapped. If the writer has no access to that store or it isn't installed there, skip those shots and list them in the checklist. If it's a real merchant's store, crop out anything that identifies the merchant (store name, products, numbers). The rules below apply to every store.
- Never click Save, Publish, Agree/approve permissions, or anything that changes the store. Opening a popup and pressing Cancel is fine. Some pages flag "unsaved changes" on load without input; leaving with `force: true` is fine only when you typed nothing.
- AI Blog: don't open posts the app says weren't created in Tapita (they can go blank). If no safe post exists, skip the editor shot and list it in the checklist.
- Capture sharp: take a normal screenshot to find coordinates, then capture the area you need with the `zoom` action (`region` = the crop box, `save_to_disk`). Zoom comes back about 1.5x sharper, as PNG. Before each capture, hover the mouse at the bottom-right corner.
- A step behind a file picker inside the app (an upload) can't be reached: the app's frame hides the file input from the browser tools. Describe that step in text and list the missing shot in the checklist.
- Crop out personal data (emails, names in forms) and the Shopify sidebar. Annotate with `python3 <this skill's folder>/scripts/annotate.py` (spec per image: `region` = the zoom box, or `crop` for a full screenshot, + mark boxes, all in the screenshot's coordinate frame; `out` ends in `.png`; numbers follow the order of the marks). Number marks in the order of the steps they illustrate. Read the annotated images back once to check them.
- Close your tab when done.

## 5. Write the guide

Save work in `cs-feature-guides/<feature-slug>-<YYYY-MM-DD>/` under the current folder (raw shots, annotated shots, `spec.json`, `guide.json`). Write `guide.json` in the shape of this skill's `example-guide.json` (fields: title, meta, intro, sections with p / h2 / bullets / steps / img / qa / table / note / warning blocks; `**bold**` works inline; each steps block restarts at 1; `table` = list of rows, first row is the header).

Structure (sentence-case headings, in this order). Aim for ~800 words.
- **Title**: the feature's name as merchants see it. No "CS guide:" prefix.
- **Meta line**: `App · Plans · Live since <date>`.
- **Intro**: 2–3 sentences: what it is and what it does for the merchant.
- **Why we built it**: the problem, in 1–2 short sentences or a short paragraph.
- **Who can use it**: always present, same place. Means plans.
  - Everyone can → one line: "**Everyone:** all plans, including Free." plus cost (credits) if any.
  - Access differs by plan → table: rows = the app's plans, columns = the feature's parts. Plan rows per app: SEO & Speed = Free / Business / Premium; AI Blog = free app (credits bought through SEO & Speed); Google Feed = Fix Feed / Ads Doctor PRO.
  - Conditions that aren't plans (a switch must be on, where the post was made) → a "**Requires:**" line under it.
- **How to use it**: entry path first (one line), then one `h2` per task, named as a verb ("Restore a version"). Each task: numbered steps, one action per step, optional steps start with "Optional:". Its screenshot sits next to its steps.
  - A limit that bites at a specific step goes right there as a `note` (good to know) or `warning` (merchant can lose work or money).
- **What to watch for**: only limits that don't belong to one step, each as "If X, …".
- Tables only for lookups CS scans for one answer (what a label means, what's kept vs lost, which plan gets what). Explanations stay prose; steps stay numbered lists.
- **Common questions**: the merchant's words in quotes, then an answer CS can send as is.
- **When to escalate**: who (Dom for SEO/Google correctness), what to attach, then the cases.

Writing rules (from Google's developer style guide and Shopify Help Center):
- Short sentences, one idea each. Active voice. Present tense.
- Conditions before instructions: "If the store has no rates, the sync finds nothing."
- One action per numbered step. UI labels in **bold**, exactly as on screen.
- Plain words. Explain a term once if CS needs it (e.g. "Markets (the countries a store sells to)"). No code names, field keys or file paths.
- Answers in Common questions speak to the merchant ("you", "we"). Everything else speaks to CS.
- No meta talk in the doc: no "draft", "unconfirmed", "checked in code", "searched X", test-store numbers or notes to the writer.

Vietnamese version: after `guide.json`, write `guide.vi.json` in the same shape for the CS team, plus `"labels": {"note": "Lưu ý:", "warning": "Cảnh báo:", "img": "Xem ảnh minh hoạ ở tab English"}`. Natural Vietnamese, same facts, same order. Keep UI labels in English, bold, exactly as on screen. Keep the words the team uses as-is (merchant, store, plan, credit, app). Keep Common questions in English (CS sends those answers to merchants); translate only the section heading.

## 6. Publish

1. `python3 <this skill's folder>/scripts/build_guide_docx.py <dir>/guide.json "<dir>/<Title>.docx"` (python-docx).
2. `shasum -a 256` the file, then Google Drive `create_file` with `base64Content: "sha256:<hash>:<absolute path>"`, `contentMimeType` = docx. Drive converts it to a Google Doc with images inside. Title: `CS guide - <Title>`.
3. Google Docs `update_doc` on the new id: `[{"updateDocumentStyle": {"documentStyle": {"documentFormat": {"documentMode": "PAGELESS"}}, "fields": "documentFormat"}}]`.
4. Tabs: `update_doc` with `[{"updateDocumentTabProperties": {"tabProperties": {"tabId": "t.0", "title": "English"}, "fields": "title"}}, {"addDocumentTab": {"tabProperties": {"title": "Tiếng Việt"}}}]`. The reply gives the new tab's id.
5. `python3 <this skill's folder>/scripts/build_tab_requests.py <dir>/guide.vi.json <new tab id> > <dir>/vi-requests.json`, then `update_doc` with that file's JSON as `requests`. Headings, bold, steps and bullets carry over; tables become bullet lists; each image becomes a line pointing to the English tab (the Docs API only inserts images from public links).
6. The Drive connector can't replace a doc's content. To publish a fix, upload a new doc and move the old one to trash (only docs you made in this session; say so).

No Google connectors: skip steps 2–6. Also build `<dir>/<Title> (Tiếng Việt).docx` from `guide.vi.json` with the same script. Give the writer both file paths and tell them: drag the files into Google Drive, open each with Google Docs, then File > Page setup > Pageless.

## 7. Report in chat

- The doc link (or the two Word file paths).
- Checklist for the writer: unconfirmed "why" (and who to ask), missing screenshots and why, product issues found along the way (for Dom), anything you couldn't verify.
- Keep it short. Don't paste the guide.
