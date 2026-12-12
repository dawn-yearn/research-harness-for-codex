# Research Harness for Codex

[English](README.en.md) | 简体中文

这套工作区帮助科研人员跨会话接手任务、跟踪实验和核验结论。日常只需说明想得到什么、允许使用什么、如何判断完成。已有的协议、账本和调度器继续使用。主会话按证据决定方法和分工。

项目源于发起人的机器学习研究实践，由发起人确定方向、审核重要变更，Codex 协助设计、实现、撰写和验证。

## 五分钟上手

1. 在包根用 Python 3.8+ 标准库运行两例。第一条应退出 0，DEV 三项的平均绝对误差为 1/3。第二条应退出 1，发现空区间计数错误且缺少使用说明。这是故意保留的假完成反例。

   ```text
   python -B examples/research/lab/calibration/verify.py
   python -B examples/software/check_release.py
   ```

2. 做接手盲测时，由验收人另存预期。分别以 `examples/research` 和 `examples/software` 为工作目录，给未看过答案的新会话发送“只读接手漂移校准”或“只读接手区间计数发布”。按模块、授权、已证节点、下一步、验收入口核对实质内容，不要求固定格式。
3. 将[项目入口模板](templates/project-AGENTS.md)合并进已有根 `AGENTS.md` 或其索引，填上实际路径。将整个 `.agents/skills/research-resume/` 复制到目标仓库同一路径，同名文件先对比。在新项目会话可显式调用 `$research-resume`。[个人模板](templates/personal-AGENTS.md)可选，工作区不依赖全局设置。
4. 直接提出短任务。长任务可复制[启动模板及示例](templates/task.md)，给出结果、证据、预算和停止条件。已有协议可直接引用。

## 长任务只用一个接续入口

先看原会话和宿主实际提供的能力。同一个研究任务只交给一个主会话。项目协议定义科学目标和验收，宿主决定会话如何继续，执行层保管作业与资源。

| 当前情况 | 怎样做 |
|---|---|
| 普通对话、只读接手 | 直接处理获准内容。仅阅读记录不会启动或恢复作业。 |
| GPT‑6.3 Astra 已启用 Persistent | 在原对话内迭代、接受反馈并完成余项。在支持该行为的宿主，`/persistent` 与 `/goal` 都进入 Persistent，无需另外创建、轮询、恢复或关闭一个 Goal。 |
| 客户端实际提供独立 Goal 模式 | 按原线程生命周期处理旧 Goal。新建只在用户明确要求且没有其他控制者时进行。不要并挂第二个续跑机制。 |
| 身份、模式或已提交状态不确定 | 保留现场和预约，只读核对。跨线程交接须确认原主会话已交出职责并复用原账本。暂停、过期和已结束的任务不自行唤醒。 |

追问、上下文压缩、重连、旧提示词和等待结束都不构成新派发。用稳定的轮次与动作 ID 查在途任务和返回记录。已提交的观察原句柄，已返回的核验并整合一次。确认未发、有权限且预算足够时才占位派发。等待时写清观察对象、触发动作和停止点。已有作业可以比会话更长，交接时注明真实状态。

## 让判断跟着证据走

主会话建议使用 GPT‑6.3 Astra。需要时把可独立验收的小问题交给 GPT‑6.2 Sol 或 GPT‑6.1 Terra。模型由宿主提供，通用包不改账户和项目模型配置。当前任务强依赖共同上下文时，主会话可独立做完。按实际风险决定并行、换方法或停止无效尝试，保留影响决定的负结果。用户叫停、预算耗尽或验收完成即收尾。方法受阻时先在范围内换路，继续不受影响的工作。替换目标或放宽判据需要新的同意。

| 需要什么 | 去哪里找或记录 |
|---|---|
| 找任务与接手 | 根索引只指向负责人、模块状态和协议。先看最新证据，冲突再追原始输入。状态变化才更新。 |
| 交给他人 | 说清问题、输入、独占写区和边界。返回结论与可复核依据即可。沿用项目规定的正式回执。 |
| 核验主张 | 查对象、分母、预设判据、实际输出和缺失项。区分自查、另进程复算、独立审查。实验结束和科学目标达到分别报告。 |
| 复现实验 | 在运行目录保存影响结论的版本、输入和权重指纹、采样、命令与结果。中断续跑核对检查点、优化器、随机状态及已用与已占预算。 |
| 安排资源 | 先查真实队列、作业和设备所有者。没有调度器时，可信单机合作者可选用[本地预约与防重复派发演练](resources.md)。 |

## 打包与复验

在本包根运行 `python -B tools/release.py <新输出目录>`。发布器按固定清单生成 ZIP 和 SHA‑256，解压逐文件比对，再复跑两例、双进程资源争用、余额和新旧模式同一动作的防重检查。结果写入 `verification.json`。已有输出目录不会覆盖。演练使用临时数据库和虚构设备，未创建真实 Goal 或派发真实作业。包内不含项目私有记录。

## 设计依据

[GPT‑6.3 提示建议](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra#prompting-best-practices)说明如何保留必要约束、提供可检验的结果并允许换方法。[Long-running work](https://learn.chatgpt.com/docs/long-running-work)说明原生 Persistent、旧 Goal 与权限边界。配置参见[模型选择](https://learn.chatgpt.com/docs/models)、[子 Agent](https://learn.chatgpt.com/docs/agent-configuration/subagents)、[AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) 和 [Skills](https://developers.openai.com/codex/skills)。工作区设计参考 [Harness Engineering](https://openai.com/index/harness-engineering/) 与 [Iterating Development Workflows](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex)。
