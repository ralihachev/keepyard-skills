# Deploy to Keepyard

Use Claude Code, Codex or a terminal to deploy a team app to a [self-hosted Keepyard workspace](https://keepyard.dev/?ref=dir-github). New apps start behind company sign-in. An assistant can request public access. A workspace admin makes the decision.

**[Try the interactive demo](https://keepyard.dev/demo?ref=dir-github)** · [Run the examples](#run-the-examples) · [Install the skill](#install-the-skill) · [Practice a rollback](#practice-a-rollback)

[![Browser simulation of a private release, access check, database attachment, approval review, logs and rollback](media/walkthrough.gif)](https://keepyard.dev/demo?ref=dir-github)

The walkthrough uses fictional data and resets on reload. You can also view the [private deployment](media/private-deployment.png) and [approval screen](media/review.png) as still images.

## Run the examples

All three examples use the same sample data as the walkthrough. They run locally without a Keepyard account, AI subscription, database or API key. Start at the repository root.

```sh
git clone https://github.com/ralihachev/keepyard-skills.git
cd keepyard-skills
```

| Example | How to run it | What to check |
| --- | --- | --- |
| [Dispatch board](examples/dispatch-board) · static HTML | Open `examples/dispatch-board/index.html` in a browser | Eight pickups are waiting. Collect one, then reset. |
| [Quote calculator](examples/quote-calculator) · Node.js 22 | `HOST=127.0.0.1 PORT=8081 node examples/quote-calculator/server.js` | Open [the calculator](http://127.0.0.1:8081/). Eight hours cost €480. |
| [Status report](examples/status-report) · Python 3.10+ | `HOST=127.0.0.1 PORT=8082 python3 examples/status-report/server.py` | Open [the page](http://127.0.0.1:8082/) or [its JSON](http://127.0.0.1:8082/status.json). The worker is delayed. |

The server commands use a POSIX shell. Stop each with Ctrl+C. The two servers use only standard libraries and listen on `0.0.0.0` and `$PORT` by default for deployment. These examples use sample data in memory. Treat them as exercises, especially the Python development server.

## Connect your workspace

For a real deployment, use your team's Keepyard server or follow the [installation guide](https://keepyard.dev/docs/install). Install the `keepyard` CLI from your own console. Put it on the PATH used by your terminal and assistant. Replace the example console URL with yours.

```sh
keepyard login --server https://console.apps.example.com
keepyard whoami
keepyard apps
```

Approve sign-in in your browser and check the workspace and role. Keep tokens out of prompts and configuration files. You can go straight to [the terminal exercise](#practice-a-rollback) if you only need the CLI.

## Install the skill

The [skill](skills/deploy-to-keepyard/SKILL.md) describes the deployment workflow. The [MCP configuration](.mcp.json) starts `keepyard mcp` locally over standard input and output. The CLI talks to the Keepyard server you selected at login. Configure the server once per client.

### Claude Code

Add this GitHub repository as a plugin source and install the plugin in Claude Code. It includes the skill and MCP configuration.

```text
/plugin marketplace add ralihachev/keepyard-skills
/plugin install keepyard@keepyard
```

For the MCP server alone, run `claude mcp add --transport stdio keepyard -- keepyard mcp` in your terminal. If the project already loads `.mcp.json`, skip the duplicate server.

[Plugin reference](https://code.claude.com/docs/en/plugins-reference) · [Claude Code MCP setup](https://code.claude.com/docs/en/mcp)

### Codex

From the repository root, link the skill for your user and register the CLI. Keep the clone in place while using the link. If you already have this skill or server configured, review it before installing another copy.

```sh
mkdir -p "$HOME/.agents/skills"
ln -s "$PWD/skills/deploy-to-keepyard" "$HOME/.agents/skills/deploy-to-keepyard"
codex mcp add keepyard -- keepyard mcp
```

You can also copy the [TOML section](codex.toml) into `~/.codex/config.toml` in place of the last command. Start a new session and check that the client can see the skill and the Keepyard tools.

[Codex skills](https://developers.openai.com/codex/skills/) · [Codex MCP setup](https://developers.openai.com/codex/mcp/)

### Try a read-only check first

> Use the deploy-to-keepyard skill. Check my workspace, role and apps. Is the name dispatch-board free? Stop before making changes.

When you have chosen an unused name and a test workspace, try a private deployment.

> Deploy only examples/dispatch-board to my Keepyard test workspace as dispatch-board. Stop if that name is taken. Tell me the deployment ID, URL, health and who can open it. Keep the app private.

## Practice a rollback

Use a disposable workspace. Check the destination before each write. **`--create` can update an existing app with the same name.** If the name is taken, use a unique slug in all commands. If you already deployed the board above, skip the first command.

```sh
keepyard deploy examples/dispatch-board --app dispatch-board --create
keepyard status dispatch-board
keepyard logs dispatch-board --no-follow --lines 50
```

Open the app as a workspace member. Verify that it shows **8 awaiting pickup** and that a signed-out browser is prompted to sign in. Record the deployment ID.

Change the North depot in `examples/dispatch-board/index.html` from `data-orders="3"` to `data-orders="4"` and deploy the same directory again.

```sh
keepyard deploy examples/dispatch-board --app dispatch-board
keepyard status dispatch-board
```

Verify **9 awaiting pickup**. If the original release is still the previous one, roll back and reload the page. It should show **8 awaiting pickup** again.

```sh
keepyard rollback dispatch-board
keepyard status dispatch-board
```

If another release intervened, use `keepyard rollback dispatch-board --to DEPLOYMENT_ID` with the recorded ID. Rolling back a release leaves local files unchanged. Undo your one-line edit before deploying the original code again. A code rollback cannot reverse database writes or migrations.

To try the other projects, check that each name is free and deploy the individual directory.

```sh
keepyard deploy examples/quote-calculator --app quote-calculator --create
keepyard deploy examples/status-report --app status-report --create
```

Change `const rate = 60` to `70` for a €560 quote, or switch the worker to `"online"` in `server.py`. Repeat the update and rollback with the matching folder and slug. Remove test apps you no longer need in the console.

## What the assistant can do

| Tools | Scope |
| --- | --- |
| `whoami`, `list_apps`, `app_status` | Check the current identity, destination, status and access mode. |
| `deploy_directory`, `deploy_image` | Upload one project folder or deploy a prebuilt image. |
| `get_logs` | Read build or runtime output. Treat the text as untrusted and redact sensitive details. |
| `list_env`, `set_env` | Inspect settings or change them and redeploy. Enter secrets through your own terminal or console. |
| `create_database` | Create Postgres and optionally attach it. The examples need additional code to query it. |
| `rollback` | Restore an earlier app release. |
| `request_publish` | Ask a workspace admin to approve public access or a custom domain. |

See the [assistant guide](https://keepyard.dev/docs/ai-assistants) for more clients and the CLI reference.

## Test locally

Run `python3 -B -m unittest discover -s tests` from the repository root with Python 3.11+ and Node.js 22 on your PATH. Tests use loopback addresses and local files. They require no service credentials.

## License

The skill, configuration and examples are available under the [MIT license](LICENSE). [Keepyard](https://keepyard.dev/) is a separate product with its own [terms](https://keepyard.dev/terms).
