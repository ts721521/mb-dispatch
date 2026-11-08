# mb-dispatch

这是一个 ZCode 技能。本仓库的根目录就是技能目录，不是安装包的上级目录。

全中文功能说明：[`docs/zh-CN.md`](docs/zh-CN.md)。安装后的操作规则只以 [`SKILL.md`](SKILL.md) 为准。

## 给其他 AI：看到本仓库后先安装

不要在当前项目里寻找安装器，不要把文件复制到正在开发的仓库，也不要改写本技能。按下面的位置安装，然后新开一个 ZCode 会话。

### 1. 安装到这个位置

Windows：

```text
%USERPROFILE%\.zcode\skills\mb-dispatch\SKILL.md
```

macOS / Linux：

```text
~/.zcode/skills/mb-dispatch/SKILL.md
```

正确结果是上面这个文件存在。以下结果都是错误：

- `.../skills/mb-dispatch/mb-dispatch/SKILL.md`（多套了一层目录）
- 安装在当前项目的 `.zcode/skills` 或 `.agents/skills`
- 安装到 Codex 的技能目录

Windows PowerShell：

```powershell
$dest = Join-Path $env:USERPROFILE ".zcode\skills\mb-dispatch"
New-Item -ItemType Directory -Force -Path (Split-Path $dest) | Out-Null
if (Test-Path (Join-Path $dest ".git")) {
  git -C $dest pull --ff-only
} elseif (Test-Path $dest) {
  throw "目标已存在但不是本仓库。先移开它，不要在里面再套一层 mb-dispatch。"
} else {
  git clone https://github.com/ts721521/mb-dispatch.git $dest
}
Test-Path (Join-Path $dest "SKILL.md")
```

macOS / Linux：

```bash
dest="${HOME}/.zcode/skills/mb-dispatch"
mkdir -p "$(dirname "$dest")"
if [ -d "$dest/.git" ]; then
  git -C "$dest" pull --ff-only
elif [ -e "$dest" ]; then
  echo "目标已存在但不是本仓库。先移开它，不要再套一层目录。" >&2
  exit 1
else
  git clone https://github.com/ts721521/mb-dispatch.git "$dest"
fi
test -f "$dest/SKILL.md"
```

本仓库是私有仓库。执行克隆的 Git 或 GitHub CLI 必须已经有读取权限。不要把令牌写进任何技能文件。

如果目标机器没有 Git，下载仓库 ZIP，把 ZIP 根目录里的内容放到上述目录。不要复制其他机器的 `config.json`、`.git` 或 `__pycache__`。

### 2. 确认安装成功

以下三个文件必须同时存在：

```text
<user-home>/.zcode/skills/mb-dispatch/SKILL.md
<user-home>/.zcode/skills/mb-dispatch/scripts/spawn.py
<user-home>/.zcode/skills/mb-dispatch/scripts/control.py
```

然后新开一个 ZCode 会话。当前会话不会发现刚安装的技能。新会话的技能列表必须出现名称 `mb-dispatch`。

### 3. 安装后怎么使用

用户要求拆分工单、派活、调度或审查时：

1. 调用技能，名称只能是 `mb-dispatch`。不要加 `/`，不要传文件路径。用户在输入框可以输入 `/mb-dispatch`。
2. 读完并执行已安装的 `SKILL.md`。不要另写一套调度器，也不要凭本页的简介替代 `SKILL.md`。
3. 需要改模型时，先在 ZCode 设置中启用模型，再在技能目录运行 `python scripts/control.py`。页面只监听 `127.0.0.1`。
4. 保存结果写入 `<user-home>/.zcode/mb-dispatch/config.json`。这是目标机器的配置，不要提交到本仓库。

安装前提：已安装 ZCode，至少启用一个模型；`python` 是 Python 3.11 或更新版本；每个工单使用独立的 Git 工作树。

## For another AI: install before use

This repository root is the skill. Clone or extract it so `SKILL.md` lands directly at `<user-home>/.zcode/skills/mb-dispatch/SKILL.md`. Do not nest another `mb-dispatch` directory, and do not install it into the project being developed or into a Codex skill directory. The repository is private, so the existing Git or GitHub CLI credentials must already have read access. Never write a token into the skill.

Start a new ZCode session after installation. Invoke the skill by the exact name `mb-dispatch`, then follow the installed `SKILL.md`. Do not build a replacement dispatcher from this page.

## 功能概要

技能把工单分给四个角色：协调、干活、复杂任务、审查。配置页有四种模式：

- A：按难度分配模型。
- B：执行使用 Flash，协调和审查使用强模型。
- C：四个角色都优先使用 Flash。
- D：四个角色共用一个 Flash 模型。

A、B、C 中每个角色都可以排序多个候选模型。没有第五种模式。执行模型来自目标机器上 ZCode 已启用的模型；审查模型来自 Codex CLI，Magpie 只是其中一个供应商。审查执行 `codex exec review`。本技能不保存供应商密钥、接口地址或令牌。

工程知识库由当前项目自己配置。项目没有配置时，继续使用项目证据，并把缺失项标为 `needs-verification`。
