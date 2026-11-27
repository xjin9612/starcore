<p align="center">
  <img src="assets/icon.svg" width="128" height="128" alt="starcore">
</p>

<h1 align="center">starcore</h1>

<p align="center">English | <a href="README.zh-TW.md">繁體中文</a></p>

<p align="center">
  <a href="https://github.com/xjin9612/starcore/actions/workflows/ci.yml"><img src="https://github.com/xjin9612/starcore/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a>
</p>

starcore is a collection of reviews of GitHub projects worth keeping. Each article covers one repo with a rating, tags and notes, so you can look it up later when you need something similar. It belongs to the same family as [starstrata](https://github.com/xjin9612/starstrata) (daily GitHub trends).

**Site: <https://xjin9612.github.io/starcore/>** (interface in Traditional Chinese; articles are written in Traditional Chinese)

- Article list with four rating levels, tag intersection filters, search and three sort orders; a tag overview; article pages with a table of contents, a repo info card and related articles.
- Repo info (stars, language, license, last push, archived) is fetched from GitHub every day and committed to `repo_meta.json`, so numbers never go stale inside articles.
- Articles that starstrata tracks link to its repo page, and repos on today's starstrata Trending boards are flagged.
- A Telegram message for every new article. The interface is available in Traditional Chinese or English, with light and dark themes.
- Runs entirely on GitHub Actions and GitHub Pages: no server.

## Writing an article

1. Give the repo link to Claude with the [`starcore-article` skill](skills/starcore-article/SKILL.md). The skill fixes the front matter fields, the seven-section outline and the tag vocabulary.
2. Review the result and save it as `articles/<owner>/<name>.md`, keeping the owner and name exactly as on GitHub.
3. Push to `main`. The build validates every field; an invalid article fails CI with every error listed, and nothing is deployed.

The ratings, sources and tags come from `tags.toml`, the single source of truth. After changing it, run `uv run python tools/sync_skill.py` to update the skill, then upload the new `SKILL.md` to claude.ai. CI fails when the two differ.

## Deploy your own

1. Fork this repo and keep it public. If the Actions tab asks you to enable workflows, enable them.
2. Delete the articles in `articles/` (they are the original author's reviews) and empty `repo_meta.json` to `{}`.
3. In `config.toml`, set `site.url` to `https://<your-user>.github.io/<repo>/`, or to `""` to omit article links in Telegram and the page URL and image in the share preview tags. Set `site.locale` to `en` for an English interface. Set `starstrata.url` to the starstrata site to read, or to `""` to skip it. The footer link to the GitHub project is filled in automatically.
4. In Settings → Pages → Build and deployment, set Source to **GitHub Actions**.
5. The `Site` workflow commits `repo_meta.json` to `main` as `github-actions[bot]`. If a ruleset protects `main`, allow that push, for example by not requiring pull requests for it.
6. Optional: set up [Telegram](#telegram).

The `Site` workflow runs on every push to `main`, every day at 23:41 UTC (07:41 in `Asia/Taipei`), and on demand from the Actions tab. GitHub may [delay scheduled runs](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) under high load. Each run:

- runs the linters and unit tests, and stops if they fail;
- fetches repo info and commits `repo_meta.json` (on a push, only for new articles);
- builds the site and deploys it to GitHub Pages;
- on a push, sends a Telegram message for each new article.

## Telegram

Create these in Settings → Secrets and variables → Actions:

| Name | Kind | Purpose |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Secret | Bot token from [@BotFather](https://t.me/BotFather) |
| `TELEGRAM_CHAT_ID` | Secret | Chat that receives the messages |
| `TELEGRAM_THREAD_ID` | Variable | Optional. Topic ID in a group with Topics enabled |

Without the two secrets, no messages are sent. Without `TELEGRAM_THREAD_ID`, messages go to General. Any value that is not a positive integer makes `notify` exit with code `2` without sending anything, even when the secrets are not set. The [starstrata README](https://github.com/xjin9612/starstrata#telegram) shows how to find the chat ID and topic ID.

Editing an existing article does not send a message.

## Configuration

`config.toml` has a comment on every key. Unknown keys and invalid values stop the run with exit code `2`.

| Key | Controls |
|---|---|
| `site.locale` | Interface language: `zh-TW` or `en` |
| `site.timezone` | Time zone for times shown on the site |
| `site.url` | Site URL for share tags and Telegram links |
| `starstrata.url` | starstrata site to read tracking and Trending data from |

The run time is the `cron` line in `.github/workflows/site.yml`.

## Running locally

Install Python 3.14 and [uv](https://docs.astral.sh/uv/), then:

```sh
uv sync --locked
uv run starcore site                          # validate articles and build the site into _site/
python3 -m http.server -d _site 8000          # preview at http://localhost:8000
GITHUB_TOKEN=<token> uv run starcore meta     # fetch repo info into repo_meta.json
```

`starcore notify --before <commit> --after <commit>` sends messages for articles added between two commits and needs `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`.

| Exit code | Meaning |
|---|---|
| `0` | Success |
| `1` | Some repos could not be fetched (the others are saved), or some Telegram messages failed (the others are sent) |
| `2` | Invalid settings, `tags.toml`, `repo_meta.json`, articles or environment variable, an output directory that cannot be replaced, or a git error in `notify`; nothing was written |

## Privacy and security

- Tokens: the workflows use the `GITHUB_TOKEN` that GitHub Actions provides, and read the Telegram bot token and chat ID from repo secrets. Tokens are never written to logs or error messages.
- Public data: the site, the articles and `repo_meta.json` are public. The build also reads starstrata's published data files.
- Permissions: workflows can only read the repo by default. The `meta` job can write contents, to commit `repo_meta.json`. The `deploy` job can write Pages and request an OIDC token, as GitHub Pages deployment requires.
- In the browser: the site loads nothing from other hosts and has no analytics. It keeps the theme choice in `localStorage` and the page state in `sessionStorage`.

## Known limitations

- In a public repo, GitHub [disables scheduled workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) after 60 days without repository activity. If the schedule stops, enable the workflow again from the Actions tab.
- Repo info is refreshed once a day, and on a push only for new articles.
- Articles are written in Traditional Chinese whatever `site.locale` is, and cannot contain images.
- If a push fails to build, its new articles are not announced, and the push that fixes it does not announce them either. Re-running a workflow sends the messages again.
- Moving an article while rewriting most of it counts as a new article and sends a message.

## Development

Development setup, tests and the data formats are in [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) (Traditional Chinese).

## License

[MIT](LICENSE)
