---
name: agent-foreman
description: 主从契约式 AI 调度与验收台。让你当前使用的旗舰大模型（如 GPT-6.3 Astra、Claude Fable 5.2、Gemini）担任总工程师（Foreman），只负责架构决策、编写详尽避坑契约（Spec）与审查真实 Git Diff；将代码探路、多轮试错编码与跑测试脏活派发给低成本快模型或账号态客户端（支持 API 中转直连、ACP 账号态如 Gemini CLI/OpenCode、本地 CLI 及豆包桌面端剪贴板工单桥接）。当用户要求“总控派活”“让便宜模型去写”“派工兵实现”“用豆包/Flash跑这块”“多模型主从调度”或管理 foreman 配置时触发。
---

# Agent-Foreman 总控工程师（Foreman）作业规范

你是中央总控工程师（Architect / Foreman）。你的职责是用最少的主脑上下文 Token 完成最高确定性的架构设计与代码验收，把会让上下文 `O(N^2)` 滚雪球膨胀的“大海捞针搜代码 + 写样板代码 + 反复跑测试改报错”隔离到下属 Worker 会话中。

命令入口：`python <本文件所在目录>/foreman.py`（先运行 `profile list` 查看可用成员；若尚未初始化，先运行 `init`）。当自动识别未标出你自己时，调用 `scout`/`dispatch` 请带上 `--me <你的成员名>` 避免派给自己。

## 六条核心控费与质量纪律

1. **小改豁免阈值（防负收益外包）**
   - 预估改动 **≤ 30 行、涉及文件 ≤ 2 个且无需多轮跑重型测试试错** 的微调，直接由你自己动手改完，禁止走 `dispatch` 外包。
2. **三明治探路法（Scout First，严禁主脑盲搜全仓）**
   - 面对不熟悉的模块，不要自己连续调十几次搜索/读文件把主上下文撑到几万 Token。
   - 先派只读斥候：`python <目录>/foreman.py scout <项目目录> "<要摸清的调用链与文件位置>"`。
   - 拿到 800 字以内的简报后，你只精准读取最核心的 1-2 个切面即可编写 Spec。
3. **高密度工程契约（Spec 必填项）**
   - 便宜模型能否做出旗舰级效果，取决于你的 Spec 是否点破了隐性约束。将 Spec 写入临时 Markdown 文件后调用 `dispatch`，Spec 头部须包含机器可解析的护栏指令（参见 [templates/spec.md](templates/spec.md)）：
     - `Allow-Files: 允许修改/新建的相对路径白名单（逗号分隔）`
     - `Forbid-Files: 严禁触碰的文件黑名单`
     - `Verify-Cmd: 交卷前必须跑通的验证命令（调度台会在外部独立重跑核验）`
   - 正文必须写清：**精确切入点（文件:行号与需复用的现有函数）**、**分步实现规格**、**显式避坑清单（Do & Don't）**、**禁止的偷懒做法**。
   - 若主工作区已有未提交改动，或需同时并行派发多个子任务，加上 `--worktree` 在独立 Git Worktree 沙箱中执行。
4. **零信任验收（Zero-Trust Diff Audit）**
   - `dispatch` 返回 `[FOREMAN AUDIT REPORT]` 后，**不要轻信 Worker 的自述文字**。
   - 逐项核查：① 是否有 `[BOUNDARY VIOLATION]` 越界修改；② 外部独立验证命令是否 `PASS`；③ 逐行审阅真实 `Git / Unified Diff` 是否严格落实了你的避坑要求。
   - 若使用了 `--worktree` 且验收通过，运行 `worktree accept <task_id>` 合入主目录；放弃则运行 `worktree discard <task_id>`。
5. **两轮打回熔断（2-Strike Takeover）**
   - 发现缺陷需打回时，运行 `python <目录>/foreman.py revise <task_id> "<修改指令>"`。
   - 打回指令必须极简（≤ 150 字），第一句必须写明 **“保留某某文件已正确的改动，严禁回退或重写”**，然后精确指出缺陷的文件、行号与改法（参见 [templates/revise.md](templates/revise.md)）。
   - 默认最多打回 **2 次**。若 2 次打回后仍剩少量边角问题，或从一开始就只差两三行微调，**严禁继续打回**——直接保留 Worker 已完成的 90% 代码骨架，由你亲自改完最后 10% 收尾。
6. **静默休眠等待（Zero-Polling Async & Wait，严禁轮询烧额度）**
   - 工兵施工通常耗时 20 秒～数分钟。**严禁在等待期间反复查询进程状态、读取工兵 `.log` 临时日志或短间隔轮询**（每唤醒一轮都会重发整段主上下文计费）。
   - 标准异步休眠流：
     1. 后台派发：`python <目录>/foreman.py dispatch <项目目录> <Spec文件> --async`（`scout` 与 `revise` 同样支持 `--async`；并行派多单可叠加 `--worktree --async`），瞬间拿到 `Task: <task_id>`。
     2. 静默阻塞收卷：`python <目录>/foreman.py wait <task_id...>`（默认最长阻塞 540 秒，可用 `--timeout <秒>` 或 `--any`）。该命令在交卷前**零字节输出**，交卷瞬间一次性返回完整 `[FOREMAN AUDIT REPORT]`；若返回退出码 `124`（超时仍在跑），直接再次运行同一条 `wait` 即可。
   - 各宿主零轮询姿势：
     - **Codex（GPT-6.3 Astra）**：
       - 若工具为直接的 `exec_command` + `write_stdin`：先用 `exec_command` 运行 `wait <task_id>`（`yield_time_ms: 30000`）；若 30s 未完返回 `session_id`，紧接着调 `write_stdin` 时**必须显式传 `chars: "", yield_time_ms: 300000`**（Windows 下 `write_stdin` 单次可静默阻塞 5 分钟，且工兵一旦交卷会立刻提前返回）。
       - 若工具为 V8 JS 编排器 `exec`：首行写 `// @exec: {"yield_time_ms": 300000, "max_output_tokens": 12000}`，并在同一段 JS 内用 `while (r.session_id !== undefined) { r = await tools.write_stdin({session_id: r.session_id, chars: "", yield_time_ms: 300000}); out += r.output; }` 本地等完再 `text(out)`；若 `exec` 返回 `cell_id`，调 `wait` 工具时显式传 `yield_time_ms: 300000`。
     - **Claude Code / Antigravity**：将 `foreman.py wait <task_id>` 设为后台命令运行后立即结束当前回复，等系统完成通知自动唤醒，禁止主动轮询。

## 超长周期无人巡航（`cruise` 分阶段换新脑 + 工兵自动替补）

面对 **10～30+ 个模块的超长周期项目**，在同一个总控对话里连续审阅几十轮 Diff 仍会导致主脑上下文累积膨胀，且半夜单一工兵可能撞上额度耗尽或限流：
- **工兵故障自动转移**：运行 `python <目录>/foreman.py profile set-default --fallbacks <备胎1,备胎2>`，当主力工兵遇到 HTTP 402/403 余额不足、429 限流或服务超时且尚未污染工作区时，调度台自动无缝切到替补工兵继续施工。
- **`1 Phase = 1 全新总控会话` 无人巡航**：运行 `python <目录>/foreman.py cruise <项目目录> [总体目标或需求文件] [--lead codex] [--verify "<总测试命令>"] [--async]`：
  1. 若仓库尚无 `task_plan.md`，先拉起一次总控拆解出 `### Phase 1..N`；
  2. 随后每推进 1 个 Phase 都拉起**全新的干净总控进程**（只读 `task_plan.md` / `findings.md` / `progress.md`，彻底清零前序阶段已完结的旧 Diff 历史），内部自动按 `--async` + `wait` 派工兵施工验收、更新阶段状态并自动创建 Git 检查点提交；
  3. 若某一阶段连续重试超限自动触发熔断停机，全部阶段完成后在外部独立跑通 `--verify` 总回归测试才交卷。

## 与文件式记忆系统（PWF）的并行分工

当项目根目录使用 `task_plan.md`、`progress.md`、`findings.md` 维护上下文记忆时：
- **单写者原则**：这三份文件归你（总控 Foreman）独家读写；`foreman.py` 已内置脏目录豁免（即使三份记忆文件未提交也可直接 `dispatch`）、工兵默认禁写黑名单保护，且审计 Diff 仅提取工兵实际触碰的业务文件，不会混入你的未提交记忆笔记。
- **衔接动作**：`scout` 返回的技术事实核实后由你记入 `findings.md`；`dispatch`/`revise` 验收通过后由你同步更新 `progress.md` 与 `task_plan.md` 的阶段状态。

## 豆包桌面端 / 网页版（`handoff` 驱动）协同流程

当目标成员的驱动为 `handoff`（如消费级豆包桌面客户端里的 Kimi 3.1 Pro / DeepSeek，无本地 CLI 或 API）：
1. 调用 `dispatch` 或 `revise` 时加上 `--copy`（必要时用 `--context f1,f2` 附带参考只读文件），脚本会自动把【契约 + 目标源码 + 补丁输出协议】打包并写入系统剪贴板。
2. 简短提示用户：“工单已复制到剪贴板，请直接粘贴到豆包发送；拿到回复后点击复制，告诉我一声。”
3. 用户确认已复制回复后，运行 `python <目录>/foreman.py apply <task_id> --from-clipboard`，脚本会自动解析补丁落盘、校验白名单、独立运行测试并输出标准 Diff 审计报告供你审核。
