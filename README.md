# Keepyard skills

A free Claude Code plugin for [Keepyard](https://keepyard.dev/?ref=dir-github), the self-hosted platform where everything your team builds with AI can run: private behind company sign-in by default, built and run in a sandbox, with logs, variables, databases and rollback.

It adds two things:

| Part | What it does |
|---|---|
| `deploy-to-keepyard` skill | Teaches Claude how to deploy a project to Keepyard and fix the usual failures: listening on `$PORT`, start scripts, lockfiles, secrets, outbound allowlists, databases. |
| `keepyard` MCP server | The tools Claude uses: `deploy_directory`, `deploy_image`, `app_status`, `list_apps`, `get_logs`, `list_env`, `set_env`, `rollback`, `create_database`, `request_publish`, `whoami`. It's the `keepyard mcp` command of the Keepyard CLI. |

Then ask in normal words: *"deploy this folder to Keepyard"*, *"why did the build fail?"*, *"add a database"*, *"roll back"*.

## Before you install

You need a Keepyard server (your company's, or one you [install yourself](https://keepyard.dev/docs/?ref=dir-github); there's a free plan) and its CLI:

```sh
curl -fsSL https://console.<your-domain>/install.sh | sh
keepyard login --server https://console.<your-domain>
```

`keepyard login` opens the console in your browser to approve the sign-in. Claude never sees a password or token.

## Install

**Claude Code, as a plugin** (skill + MCP server):

```
/plugin marketplace add ralihachev/keepyard-skills
/plugin install keepyard@keepyard
```

**Only the MCP server:**

```sh
claude mcp add keepyard -- keepyard mcp
```

**Only the skill** (Claude Code or other agents that read SKILL.md): copy `skills/deploy-to-keepyard` into `~/.claude/skills/`, or use [skills.sh](https://skills.sh):

```
npx skills add ralihachev/keepyard-skills
```

## What it can and can't do

- New apps are **private**. Claude can *ask* for an app to be made public (`request_publish`), but a workspace admin approves or rejects that in the console.
- `.env` files and private keys are never uploaded. Secrets go in with `set_env` or `keepyard env import .env`.
- The token Claude uses is scoped to your workspace and role, expires, and every action shows up in the audit log as you, via the agent.
- Deleting apps and changing who can open them happen in the console, not through Claude.

## License

MIT. See [LICENSE](LICENSE). Keepyard itself is a separate product with its own terms: [keepyard.dev](https://keepyard.dev/?ref=dir-github).
