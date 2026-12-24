<div align="center">

# 🛠️ agent-foreman

**零依赖的“强脑总控 + 快手施工”契约式 AI 编程调度与验收台**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen.svg)](#快速安装与初始化)
[![Agent Skill](https://img.shields.io/badge/Agent_Skill-Claude_%7C_Codex_%7C_Gemini-orange.svg)](#1-克隆并挂载为全局-agent-skill)
[![GitHub Stars](https://img.shields.io/github/stars/youngman05/agent-foreman?style=social)](https://github.com/youngman05/agent-foreman)

[English](./README_EN.md) | **简体中文**

</div>

让昂贵的旗舰大模型（如 GPT-6.3 Astra、Claude Fable 5.2）只担任**总工程师（Foreman）**——专注于架构设计、编写高密度避坑契约（Spec）和审查真实代码 Diff；把最消耗上下文轮数的“代码探路、样板实现、反复跑测试改报错”外包给便宜快模型或包月账号客户端（如 DeepSeek V4.1 Flash、Kimi K3.1 Pro、Gemini CLI）。

不同于 Orca、T3 Code 等需要人类自己开十几个窗口盯盘的重型桌面控制台，`agent-foreman` **没有臃肿的 GUI，纯 Python 3.9+ 标准库实现（零 `pip` 第三方依赖）**。它既可以作为 **Agent Skill** 直接挂载到 Claude Code、Codex、Antigravity、OpenCode 中由主脑 AI 自动调用，也可以作为独立命令行工具使用。

---

## 终端启动界面预览

执行 `cruise` 或在交互终端中运行 `status` 时，顶部会先输出 6 行 `ANSI Shadow` 24-bit Truecolor 渐变启动 Logo，下方无缝衔接现有进度看板（非 TTY 管道自动剥离颜色、窄屏自动退化为单行徽标、非 UTF-8 终端自动退化为纯 ASCII）：

<p align="center">
  <img src="./assets/terminal-banner-preview.svg" alt="agent-foreman 终端启动 Logo 与巡航看板预览" width="618" />
</p>

支持通过环境变量按需定制：

| 环境变量 | 说明 |
| :--- | :--- |
| `AGENT_FOREMAN_THEME` | 渐变配色主题：`forge`（默认锻炉琥珀）/ `cyber`（棱镜青紫）/ `emerald`（巡航翠绿） |
| `AGENT_FOREMAN_BANNER=0` | 关闭顶部启动 Logo |
| `AGENT_FOREMAN_COLOR=0\|1` | 强制关闭 / 开启 24-bit ANSI 颜色 |
| `NO_COLOR=1` | 遵循通用标准禁用终端颜色 |

---

## 💡 解决的核心痛点：为什么多模型分工能省下 70%+ 成本而不降质？

1. **隔离 `O(N^2)` 试错滚雪球成本**：Coding Agent 单干时，“搜文件 -> 改代码 -> 跑单测报错 -> 读堆栈 -> 再改”动辄循环 15~25 步，前期的几万 Token 上下文会在每一步被重复计费发送。`agent-foreman` 将多步试错循环完全关在便宜工兵的独立会话里，总控主脑只付出 **1 次契约输出 + 1 次干净 Diff 审阅**。
2. **用“高密度工程契约”抹平模型代差**：资深工程师给便宜模型写清切入行号、复用模块和避坑边界后，产出质量极度接近旗舰模型。`agent-foreman` 通过标准化的 6 段式 Spec 模板让旗舰主脑替你写出这份详尽契约。
3. **零信任外部验收（Zero-Trust Diff Audit）**：便宜模型容易“谎报军情”（声称测试已过或顺手改坏无关文件）。工兵交卷后，调度台在**外部独立执行**：
   - 文件快照比对与 **白名单/黑名单越界核查**；
   - **外部独立重跑测试命令（`--verify`）**，杜绝伪造测试结果；
   - 自动提取真实的 **Git / Unified Diff**（含新建未跟踪文件）喂回主脑审核。
4. **两轮打回熔断保护（2-Strike Circuit Breaker）**：支持带会话记忆原地打回续改（`revise`），默认最多打回 2 次；超限自动熔断并提示主脑直接接管最后 10% 收尾，杜绝死循环烧钱。
5. **原生兼容文件式记忆工作流（PWF）**：对仓库根目录的 `task_plan.md`、`progress.md`、`findings.md` 内置脏目录检查自动豁免、工兵默认禁写保护及审计 Diff 自动过滤，无需塞入 `.gitignore` 即可与上下文记忆系统零冲突并行。

---

## 🏗️ 工作流架构

```mermaid
flowchart LR
    U["开发者"] --> F["总控主脑 (Foreman)<br/>Claude / GPT / Gemini"]
    F -- "1. scout (只读探路)" --> W["工兵 / 斥候 (Worker)<br/>DeepSeek Flash / Kimi / Gemini"]
    W -- "800字结构化代码地图" --> F
    F -- "2. dispatch (6段式避坑Spec)" --> W
    W -- "内部多轮编码与自检循环" --> A["零信任外部审计台"]
    A -- "快照越界检查 + 独立跑单测 + 真实Git Diff" --> F
    F -- "3a. 发现缺陷: revise (<=2轮原会话打回)" --> W
    F -- "3b. 验收通过 / 熔断接管" --> U
```

---

## 🔌 四大统一驱动：通吃“API 中转站 + 本地客户端账号 + 网页/桌面聊天端”

实际开发中，不同模型的计费与鉴权方式往往并不统一。`agent-foreman` 内置四种驱动，可在同一配置中自由混搭：

| 驱动类型 | 适用渠道与代表工具 | 鉴权方式 | 核心优势 |
| :--- | :--- | :--- | :--- |
| **`api`** | API 中转聚合站、DeepSeek 官方、火山方舟 Coding Plan | 环境变量 / `.env` 文件（支持 `openai` 与 `anthropic` 双协议） | **零外部 CLI 依赖**；内置精简 6 工具循环，系统提示词固定税仅约 **600 Tokens**（比拉起重型 CLI 省 95% 冷启动税） |
| **`acp`** | `gemini --acp`、`opencode acp`、`kimi acp`、`qwen --acp`、`dsh` | **复用本地客户端已登录的账号态（OAuth）** | 无需提取 API Key，直接吃满 Google / Kimi 等客户端账号自带额度；只读探路模式下物理拦截写权限请求 |
| **`claude` / `codex` / `agy`** | Claude Code CLI、Codex CLI、Antigravity CLI | 现有 CLI 登录态或通过 `--env-file` 注入独立中转站配置 | 剥离父会话环境变量防嵌套冲突；支持给同一 CLI 挂载便宜模型配置当工兵，不污染主力终端 |
| **`handoff`** | **消费级豆包桌面端 / 网页版**（如豆包内的 Kimi 3.1 Pro / DeepSeek）等无 CLI/API 的纯聊天应用 | 桌面/网页端扫码账号（零逆向、100% 合规剪贴板桥接） | 一键将【契约 + 目标源码 + 补丁协议】打包写入系统剪贴板；复制聊天回复后运行 `apply` 自动解析落盘、跑单测并出 Diff 审计报告 |

---

## 🚀 快速安装与初始化

仅需 **Python 3.9+** 与 **Git**，无需 `pip install` 任何依赖。

### 1. 克隆并挂载为全局 Agent Skill

**macOS / Linux:**

```bash
git clone https://github.com/youngman05/agent-foreman.git ~/.agents/skills/agent-foreman

# 挂载给 Claude Code
mkdir -p ~/.claude/skills && ln -sfn ~/.agents/skills/agent-foreman ~/.claude/skills/agent-foreman

# 挂载给 Antigravity / Gemini
mkdir -p ~/.gemini/config/skills && ln -sfn ~/.agents/skills/agent-foreman ~/.gemini/config/skills/agent-foreman

# 初始化并自动扫描本机已安装的 CLI/ACP 工具
python3 ~/.agents/skills/agent-foreman/foreman.py init
```

**Windows (PowerShell):**

```powershell
git clone https://github.com/youngman05/agent-foreman.git "$env:USERPROFILE\.agents\skills\agent-foreman"

# 挂载给 Claude Code 与 Antigravity（目录联接无需管理员权限）
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.claude\skills" | Out-Null
cmd /c mklink /J "$env:USERPROFILE\.claude\skills\agent-foreman" "$env:USERPROFILE\.agents\skills\agent-foreman"

New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.gemini\config\skills" | Out-Null
cmd /c mklink /J "$env:USERPROFILE\.gemini\config\skills\agent-foreman" "$env:USERPROFILE\.agents\skills\agent-foreman"

# 初始化配置
python "$env:USERPROFILE\.agents\skills\agent-foreman\foreman.py" init
```

装好后，直接在 Claude Code、Codex 或 Antigravity 中对主脑说：
- *“你当总控，先派斥候摸一下这个仓库的鉴权模块，然后写详细 Spec 派给 `ds-flash` 去实现，审完 Diff 没问题再告诉我。”*
- *“把这块重构打包给豆包（`doubao-handoff`），复制到剪贴板。”*

---

## 典型渠道配置实战

配置文件默认位于 `~/.config/agent-foreman/config.json`，**绝不保存明文 API Key**（仅记录环境变量名或你自己保管的 `.env` 路径）。

### 场景 A：接入 API 中转站的便宜快模型（推荐，极低固定 Token 税）

```bash
# 1. 注册一个直连中转站的 DeepSeek V4.1 Flash 工兵
python foreman.py profile add-api ds-flash \
  --protocol openai \
  --base-url https://your-relay.example.com/v1 \
  --model deepseek-v4.1-flash \
  --api-key-env RELAY_API_KEY

# （若中转站或套餐使用 Anthropic /v1/messages 协议，将 --protocol 设为 anthropic 即可）

# 2. 设为默认施工工兵
python foreman.py profile set-default --worker ds-flash
```

### 场景 B：复用本机已用账号登录的 Gemini CLI 当免费探路斥候

只要终端里执行过 `gemini` 完成 Google 账号登录，`python foreman.py init` 会自动识别并注册 `gemini`（走 `gemini --acp`）：

```bash
python foreman.py profile set-default --scout gemini
```

### 场景 C：给 Claude Code / Codex CLI 挂载独立中转 `.env` 当工兵

如果你希望直接借用 Claude Code CLI 现成的工具链，但在做工兵时切到便宜模型，建一个 `~/.config/agent-foreman/cheap.env`（写入 `ANTHROPIC_BASE_URL=...`、`ANTHROPIC_AUTH_TOKEN=...`、`ANTHROPIC_MODEL=deepseek-v4.1-flash`）：

```bash
python foreman.py profile add-cli claude-cheap \
  --driver claude \
  --env-file ~/.config/agent-foreman/cheap.env \
  -- claude
```

### 场景 D：配合消费级豆包桌面端（内含 Kimi 3.1 Pro / DeepSeek，无 CLI/API）

`init` 已默认注册 `doubao-handoff` 成员：

```bash
# 1. 生成内嵌相关源码与补丁协议的工单包，并一键写入系统剪贴板
python foreman.py dispatch ./my-project ./spec.md --to doubao-handoff --copy

# 2. 切到豆包桌面客户端 Ctrl+V 发送 -> 点击复制豆包回复 -> 一键解析补丁落盘 + 独立跑单测 + 输出真实 Git Diff
python foreman.py apply <task_id> --from-clipboard

# 3. 若测试未过或主脑审出问题，一键生成打回追问包写入剪贴板
python foreman.py revise <task_id> "保留 a.py 不变；b.py 第 42 行需补充空指针判断" --copy
```

---

## 核心命令速查

```text
# 成员配置管理
python foreman.py init
python foreman.py profile list
python foreman.py profile add-api <name> --protocol <openai|anthropic> --base-url <URL> --model <M> [--api-key-env VAR] [--env-file F]
python foreman.py profile add-cli <name> --driver <acp|claude|codex|agy> [--model M] [--effort E] [--env-file F] -- <cmd...>
python foreman.py profile add-handoff <name> [--label 描述]
python foreman.py profile set-default [--scout S] [--worker W] [--fallbacks w1,w2]

# 1. 只读探路（物理隐藏/拒绝写权限 + 事后快照校验；加 --async 可后台运行）
python foreman.py scout <项目目录> "<探路问题或文件>" [--to <成员>] [--copy] [--async]

# 2. 契约派单（支持从 Spec 自动提取 Allow-Files / Forbid-Files / Verify-Cmd；加 --async 立即返回 Task ID）
python foreman.py dispatch <项目目录> <Spec文本或文件> \
  [--to <成员>] [--allow f1,f2] [--forbid f3] [--verify "pytest -q"] \
  [--worktree] [--max-revise 2] [--allow-dirty] [--copy] [--async]

# 3. 原会话打回重改（超出 max-revise 自动触发熔断拦截）
python foreman.py revise <task_id> "<修改意见或文件>" [--verify "pytest -q"] [--copy] [--force] [--async]

# 3b. 静默阻塞等待后台任务（等待期间零输出防主脑轮询烧额度，交卷后一次性输出完整审计报告）
python foreman.py wait <task_id...> [--timeout 540] [--any]

# 3c. 超长项目无人值守巡航（按 task_plan.md 每阶段拉起全新干净总控会话接力派单 + 自动检查点提交 + 总回归门禁）
python foreman.py cruise <项目目录> [总体目标文本或需求文件] [--lead codex] [--verify "pytest -q"] [--max-phases 30] [--async]

# 4. 网页/桌面端回复补丁回填与验收
python foreman.py apply <task_id> [--from-clipboard | --reply-file <文件路径>]

# 5. Git Worktree 独立沙箱生命周期（并行派单互不干扰）
python foreman.py worktree list
python foreman.py worktree accept <task_id>
python foreman.py worktree discard <task_id>

# 6. 查看隔离工具步数、打回率与 API 工兵 Token 消耗账本
python foreman.py stats [--reset]
```

标准 6 段式派单 Spec 模板见 [templates/spec.md](./templates/spec.md)，完整示例见 [examples/sample_spec.md](./examples/sample_spec.md)。

---

## 本地测试与质量校验

仓库内置完整无网络模拟测试套件（覆盖 OpenAI/Anthropic 双协议 API 模拟服务、ACP JSON-RPC 模拟进程、Handoff 补丁解析、Git Worktree 沙箱合入与销毁、白名单越界拦截与打回熔断）：

```bash
python tests/lint_repo.py
python -m unittest discover -s tests -p "test_*.py" -v
```

---

## 致谢与开源协议

- 跨本地 CLI 与 ACP（Agent Client Protocol）进程的自动发现及通信机制部分参考了 [KKKKhazix/khazix-skills (`agent-cast`)](https://github.com/KKKKhazix/khazix-skills/tree/main/agent-cast) 的优秀实践，特此致谢。
- 本项目基于 [MIT License](./LICENSE) 开源。
