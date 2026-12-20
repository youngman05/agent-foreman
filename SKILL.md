---
name: agent-foreman
description: 主从契约式 AI 调度、验收与多阶段无人巡航台。当用户要求“总控派活”“派工兵实现”“用Flash/便宜模型去写”“无人巡航/无人值守”“从 Phase/face X 一路自动跑到结束”“后台连续跑完所有阶段”或管理 foreman 配置时触发：让旗舰模型只做架构拆解、写避坑 Spec 与审真实 Git Diff，把探路、多轮试错编码与单测隔离给便宜工兵，支持静默休眠 wait 与按 task_plan.md 每阶段换全新会话自动接力巡航。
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

## 超长周期无人巡航（桌面端自然语言一键触发 `cruise`）

当用户在桌面端用自然语言吩咐**“启动无人值守巡航 / 从 Phase（语音常识别为 face）X 一路自动跑到结束 / 后台不停跑完所有阶段”**时，**无需用户提供 Python 命令，由你直接代为拼装并拉起 `cruise` 守护进程**（切勿在当前单个聊天窗口里硬撑跑完十几个阶段）：
1. **起飞前自动整备**：若工作区有已验证通过但未提交的改动，先 `git commit` 保存基线检查点；根据用户指定的起始阶段加上 `--from-phase <N>`，若涉及远端 GPU/集群长耗时训练则加上 `--phase-timeout 240`（4 小时/阶段）及 `--verify "<本地回归测试命令>"`。
2. **三端桌面宿主防断连启动姿势（必看，防宿主关闭单次命令时误杀子进程）**：
   - **Antigravity 桌面端**：调用 `run_command`（设 `IsDaemon=true`）直接运行同步命令 `python <目录>/foreman.py cruise <项目目录> --lead codex [--from-phase N] [--phase-timeout 240] [--verify "..."]`（**勿加 `--async`**），启动后立即结束当前回复，0 Token 等待后台完成通知。
   - **Claude Code 桌面端 / CLI**：调用 Bash 工具（设 `run_in_background: true`）直接运行上述同步 `cruise` 命令（勿加 `--async`），启动后立即结束回复等完成通知。
   - **Codex 桌面端（GPT-6.3 Astra）**：
     - 中短途巡航（预计 ≤1 小时）：运行 `cruise ... --async` 后紧接 `foreman.py wait <cruise_id> --timeout 3600`（配合 `yield_time_ms: 300000` 静默收卷汇报）；
     - 数小时通宵巡航（如多阶段 GPU 训练）：用 `Start-Process powershell -WindowStyle Minimized -WorkingDirectory "<项目目录>" -ArgumentList "-NoExit","-Command","python '<目录>/foreman.py' cruise . --lead codex --from-phase N --phase-timeout 240"` 拉起独立最小化守护窗口后立即结束当前聊天回合（聊天端 **0 Token**，任务栏窗口随时可点开看实时阶段进度）。
3. **工兵故障自动转移**：通过 `profile set-default --fallbacks <备胎1,备胎2>` 配置替补链，主力工兵遇 402/403 余额不足或 429 限流时自动无缝切换。
   - **联网调研分流（`researcher`）**：默认代码工兵（如 `ds-flash`）没有内置联网搜索工具；通过 `profile set-default --researcher <联网工兵>` 配置（当前为 `agy-helium`）。凡涉及文献调研、论文查找、GitHub 仓库调研或在线查文档的工单，一律加 `--to <联网工兵>` 派发。
4. **第二大脑独立盲审（默认开启，可一句话关闭）**：
   - **默认开启**：未明确要求关闭时，`cruise` 自动启用异构第二大脑盲审（可通过 `profile set-default --consultant <主顾问> --consultant-fallbacks <备胎1,备胎2>` 配置替补链，如 `agy-carbon → agy-opus` 分别消耗 Antigravity 的 Gemini 池与独立 Claude 池；未指定则自动跨家族挑选）。在**起飞前计划定稿、前两轮自愈未收敛（最后一轮前破局）、阶段阻断停机前、最终总回归失败** 节点自动只喂客观事实（不喂原辩护思路）做盲审诊断，并注入下一轮总控会话。
   - **额度耗尽降级策略**：第一顾问遇到额度耗尽/限流/超时时自动切到替补顾问；全部候选不可用时打印告警并安全降级为单主脑继续主流程，**绝不中断 `cruise` 主任务**。
   - **自然语言关闭开关**：只要用户在开局或指令里说了类似 **“本次只用 Astra 一种模型 / 不开启第二大脑盲审 / 关闭盲审 / 不用第二大脑”**，调用 `cruise` 时**必须显式加上 `--no-consult`**（进度看板会显示 `盲审: 已关闭（单主脑模式）`）。
   - **交互式会话按需调用**：若在普通对话中遇到工单 2 次打回熔断或重大负结果，主动运行 `python <目录>/foreman.py consult <项目目录> "<客观事实或报错>" --diff` 打破锚定死循环。
5. **三轮自愈闭环与门禁硬停机**：
   - 默认 `--max-retries 2`（每个阶段最多 **3 轮**“查原因 → 派工兵改 → 复验”闭环）：前 2 轮由主总控独立修复复验，仍未收敛时自动拉起第二大脑盲审再进行第 3 轮；涉及 GPU/外部实验的 `task_plan.md` 阶段应拆分 `诊断配额` 与 `修复复验配额`，避免明确 bug 被卡在复验门外。
   - 只有连续 3 轮仍未通过，或确认遇到代码无法解决的硬阻塞（如硬件/几何死锁），总控才标 `**Status:** blocked` + `**Gate:** fail`（无外部/物理门禁的阶段标 `**Gate:** na`）。`cruise` 检测到 `blocked` / `negative` / `Gate: fail` 后会先自动存档现场并触发 1 次盲审，随后以 **`exit 4` 立即停机**（看板标记 `[!]`），防止后续阶段空跑；确需跳过强跑时显式加 `--continue-on-negative`。

## 与 ContextMemory 三件套的并行分工（原 PWF）

当项目根目录使用 `task_plan.md`、`progress.md`、`findings.md` 维护 ContextMemory 上下文记忆时：
- **单写者原则**：这三份文件归你（总控 Foreman）独家读写；`foreman.py` 已内置脏目录豁免（即使三份记忆文件未提交也可直接 `dispatch`）、工兵默认禁写黑名单保护，且审计 Diff 仅提取工兵实际触碰的业务文件，不会混入你的未提交记忆笔记。
- **阶段双向锚点**：可在 `task_plan.md` 每个 Phase 下可选填写 `- **Verify:** <命令>` 与 `- **Allow-Scope:** <范围>`；派单时可传 `--phase N`（不传时自动绑定当前 `in_progress` 阶段），账本会按项目+阶段聚合派单/打回/未过/耗时，供 `foreman.py status` 展示。
- **盲审上下文**：`cruise` 触发阻断停机、重试防死循环或 `verify_each` 失败盲审时，会自动附带只读隔离标记（`---BEGIN MEMORY DATA ...---`）包裹的 `findings.md` 摘录与 `progress.md` 末尾进展，防止第二大脑重复建议已排除路线。
- **外部调研隔离**：联网文献/网页调研结果核实后统一写入 `findings.md`，**严禁将外部网页原始内容直接写入 `task_plan.md`**。
- **衔接动作**：`scout` 返回的技术事实核实后由你记入 `findings.md`；`dispatch`/`revise` 验收通过后由你同步更新 `progress.md` 与 `task_plan.md` 的阶段状态。

## 豆包桌面端 / 网页版（`handoff` 驱动）协同流程

当目标成员的驱动为 `handoff`（如消费级豆包桌面客户端里的 Kimi 3.1 Pro / DeepSeek，无本地 CLI 或 API）：
1. 调用 `dispatch` 或 `revise` 时加上 `--copy`（必要时用 `--context f1,f2` 附带参考只读文件），脚本会自动把【契约 + 目标源码 + 补丁输出协议】打包并写入系统剪贴板。
2. 简短提示用户：“工单已复制到剪贴板，请直接粘贴到豆包发送；拿到回复后点击复制，告诉我一声。”
3. 用户确认已复制回复后，运行 `python <目录>/foreman.py apply <task_id> --from-clipboard`，脚本会自动解析补丁落盘、校验白名单、独立运行测试并输出标准 Diff 审计报告供你审核。
