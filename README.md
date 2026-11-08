# mb-dispatch for ZCode

全中文介绍与功能说明：[`docs/zh-CN.md`](docs/zh-CN.md)。

`mb-dispatch` assigns ZCode issue work to four roles: coordinator, worker, complex, and reviewer. It selects models from the ZCode installation on the machine where it runs and saves its own choices separately from provider credentials.

This repository contains the distributable skill only. It does not contain a machine-specific model catalog, dispatch configuration, credentials, session state, or cached Python files.

## Requirements

- ZCode with at least one enabled model in `~/.zcode/v2/config.json`.
- Python 3.11 or newer available as `python`.
- A prepared Git worktree for each issue. On Windows, the default location is `<user-home>\mbw\<project-key>\<branch>`.
- Optional project-specific settings for the issue tracker and engineering knowledge source. This skill does not assume a repository URL, host, or local path.

## Install

Copy this repository's contents to:

```text
<user-home>/.zcode/skills/mb-dispatch/
```

Do not copy `__pycache__`, `.git`, or another machine's `~/.zcode/mb-dispatch/config.json`. Restart ZCode or start a new session so the installed skill is discovered.

## Configure models

Open the local configuration page from the installed skill directory:

```powershell
python scripts/control.py
```

The page listens only on `127.0.0.1` and can configure:

- A: route by difficulty.
- B: Flash for execution, strong models for coordination and review.
- C: Flash first for every role.
- D: one shared Flash model for every role.

Every role can have its own ordered model fallback list in modes A–C. The page reads ZCode's enabled models but cannot add providers, edit endpoints, or view credentials. Add or enable models in ZCode first, then use **重新读取 ZCode 模型** and save.

Configuration is stored at:

```text
<user-home>/.zcode/mb-dispatch/config.json
```

It applies to later work across all projects and does not change work already running.

## Knowledge source

The skill consults a knowledge repository only when the current project configures one and the project itself does not answer the question. Without that project configuration, it continues from project evidence and marks the missing source as `needs-verification`.

## Safety boundary

The dispatcher stores no provider credentials, endpoints, headers, tokens, or environment values. Keep those in ZCode's own provider configuration.
