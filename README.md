# agents-md-sync

**Keep AGENTS.md, CLAUDE.md, Cursor rules, and GitHub Copilot instructions in sync from one source file. Includes a linter for weak agent instructions and a `check` command for CI. Python CLI, zero dependencies.**

[![CI](https://github.com/metraflaxtech-png/agents-md-sync/actions/workflows/ci.yml/badge.svg)](https://github.com/metraflaxtech-png/agents-md-sync/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)

Every AI coding tool wants its own instruction file: `AGENTS.md` for Codex and others, `CLAUDE.md` for Claude Code, `.cursor/rules/*.mdc` for Cursor, `.github/copilot-instructions.md` for Copilot, `GEMINI.md` for Gemini CLI. Keeping them identical by hand does not last. Write the instructions **once**, generate the rest, and fail CI if they drift.

## Quick start (under a minute)

```bash
pipx install git+https://github.com/metraflaxtech-png/agents-md-sync.git
# or: uvx --from git+https://github.com/metraflaxtech-png/agents-md-sync.git agents-md-sync --help

cd your-project
agents-md-sync init      # imports your existing AGENTS.md / CLAUDE.md, or writes a template
agents-md-sync lint      # is the file any good?
agents-md-sync sync      # writes AGENTS.md, CLAUDE.md, .cursor/rules/project.mdc, .github/copilot-instructions.md
```

Your source of truth is `.agents/instructions.md`. Commit it and the generated files together.

## Example output

```text
$ agents-md-sync lint
.agents/instructions.md:13: warning AMS006 vague: say which conventions to follow (naming, error handling, file layout)
0 error(s), 1 warning(s)

$ agents-md-sync sync --targets agents,claude,cursor,copilot,gemini
  created  AGENTS.md
  created  CLAUDE.md
  created  .cursor/rules/project.mdc
  created  .github/copilot-instructions.md
  created  GEMINI.md

$ agents-md-sync check
in sync
```

See the full result in [`examples/demo`](examples/demo).

## Per-tool sections

Most instructions are shared, but some are tool-specific. Wrap them in markers; the markers never appear in output.

```markdown
<!-- only: claude -->
Prefer plan mode for schema changes.
<!-- end -->

<!-- except: copilot -->
Run `pytest` before finishing.
<!-- end -->
```

`only: a, b` includes the block for just those targets. `except: a, b` includes it for all the others.
Use `only: cline` for Cline-specific instructions or `except: cline` to omit a block from those rules.

## Targets

| Key | File | Used by |
| --- | --- | --- |
| `agents` | `AGENTS.md` | Codex, Cursor, Copilot agent, Jules, and other tools that read AGENTS.md |
| `claude` | `CLAUDE.md` | Claude Code |
| `cursor` | `.cursor/rules/project.mdc` | Cursor (written with `alwaysApply: true`) |
| `copilot` | `.github/copilot-instructions.md` | GitHub Copilot custom instructions |
| `gemini` | `GEMINI.md` | Gemini CLI (opt-in with `--targets`) |
| `cline` | `.clinerules/project.md` | [Cline rules](https://docs.cline.bot/customization/cline-rules) (opt-in with `--targets`) |

Default targets are the first four. Choose with `--targets agents,claude`.

To skip repeating flags, add `.agents/sync.json`:

```json
{
  "source": ".agents/instructions.md",
  "targets": ["agents", "claude"]
}
```

CLI flags override the file. Unknown target names in the file are an error.


## Commands

| Command | What it does |
| --- | --- |
| `init` | Creates `.agents/instructions.md` from an existing `AGENTS.md`, `CLAUDE.md`, or Copilot file (never one it generated), else a template |
| `sync` | Writes every target; prints `created`, `updated`, or `unchanged`; safe to re-run |
| `check` | Exit 1 if any target is missing or differs from what `sync` would write. `--diff` prints a unified diff of each stale file to stderr |
| `lint` | Flags problems in the source. `--strict` fails on warnings too |

### Lint rules

| Code | Severity | Meaning |
| --- | --- | --- |
| AMS001 | error | Source is empty |
| AMS002 | error | Bad `only`/`except` block (unknown target, unclosed, nested) |
| AMS003 | warning | No `# Title` heading |
| AMS004 | warning | Over 12,000 characters; long instruction files get followed less reliably |
| AMS005 | warning | No build/test/lint commands |
| AMS006 | warning | Vague advice such as "write clean code" or "follow best practices" |
| AMS007 | warning | Duplicate line |
| AMS008 | error | Unclosed code fence |
| AMS009 | warning | Duplicate section heading (case-insensitive, outside code fences) |
| AMS010 | warning | Mentions a tool command (npm, cargo, go test, pytest, ...) with no matching project file in the root |

## Use it in CI

**GitHub Actions**

```yaml
- run: pipx install git+https://github.com/metraflaxtech-png/agents-md-sync.git
- run: agents-md-sync lint --strict && agents-md-sync check
```

**pre-commit**: fail the commit when the generated files drift, and lint the source file when it changes.

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/metraflaxtech-png/agents-md-sync
    rev: v0.4.0
    hooks:
      - id: agents-md-sync-check
      - id: agents-md-sync-lint
```

## FAQ

**What is AGENTS.md?**
A plain Markdown file in your repo root with instructions for AI coding agents (build commands, conventions, boundaries). Many agents read it; Claude Code reads `CLAUDE.md`, and Cursor and Copilot have their own formats.

**Can I symlink CLAUDE.md to AGENTS.md instead?**
Yes, that works for two identical files, and it is simpler. This tool is for when you also want Cursor rules and Copilot files, per-tool sections, linting, or a CI guard that nobody hand-edited a copy.

**Does it overwrite my existing files?**
`sync` overwrites generated targets, which is the point. Run `init` first so your existing `AGENTS.md` or `CLAUDE.md` content becomes the source, then commit before your first `sync`.

**How long should my AGENTS.md or CLAUDE.md be?**
Short and specific. List exact commands, conventions that are not obvious from the code, and hard boundaries. The linter warns past 12,000 characters.

**Does it work on Windows?**
It is pure Python with no shell calls and should; CI currently runs on Linux only.

**How do I add another agent's file format?**
Add a target in `core.py`; see [CONTRIBUTING.md](CONTRIBUTING.md).

## Development

```bash
python3 -m pip install -e ".[dev]"
python3 -m pytest
```

CI runs on Python 3.10–3.13 and dogfoods this repo's own instruction files. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [good first issues](https://github.com/metraflaxtech-png/agents-md-sync/labels/good%20first%20issue). Questions or ideas? Open a [discussion](https://github.com/metraflaxtech-png/agents-md-sync/discussions). Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Contributors

Thanks to everyone who has contributed:

- [@s1reyash](https://github.com/s1reyash) — AMS010 lint rule for unused project tool commands, and `check --diff`
- [@haseemajaz](https://github.com/haseemajaz) — AMS009 lint rule for duplicate headings

## License

[MIT](LICENSE) © 2026 Sangram More

## More from metraflaxtech-png

- [llm-output-extract](https://github.com/metraflaxtech-png/llm-output-extract): extract and validate structured output from LLM replies (Markdown fences, broken JSON, XML/tool-call tags, JSON Schema checks)
- [claude-code-subagents](https://github.com/metraflaxtech-png/claude-code-subagents): ready-to-use Claude Code subagents (code-reviewer, test-writer, doc-updater, debugger, security-auditor) plus a subagent front matter linter
- [claude-code-hooks-starter](https://github.com/metraflaxtech-png/claude-code-hooks-starter): tested Claude Code hooks that block secret-file edits, auto-format after edits, and run tests on Stop
- [mcp-server-test-runner](https://github.com/metraflaxtech-png/mcp-server-test-runner): MCP server that lets AI coding agents run your tests (pytest, go test, cargo, Jest, Vitest) and get structured failures
- [agent-toolbelt](https://github.com/metraflaxtech-png/agent-toolbelt): ready-to-use skills, rules, and prompts for AI coding agents (Claude Code, Cursor, AGENTS.md)
- [prompttest](https://github.com/metraflaxtech-png/prompttest): regression-test LLM prompts with YAML suites in CI
- [mcp-server-repo-context](https://github.com/metraflaxtech-png/mcp-server-repo-context): MCP server giving Claude Code and Cursor token-budgeted repo context
- [mcp-server-docs-search](https://github.com/metraflaxtech-png/mcp-server-docs-search): MCP server that lets AI agents search your local Markdown docs
- [llm-tool-schema-lint](https://github.com/metraflaxtech-png/llm-tool-schema-lint): lint LLM function-calling and MCP tool schemas before your model sees them
- [mcp-server-git-history](https://github.com/metraflaxtech-png/mcp-server-git-history): MCP server giving AI coding agents read-only git history (blame, line history, churn)
