# 协作预约与防重复派发

已有调度器时，在原队列按同一轮次和动作 ID 查询、预约、回收。下例只供没有调度器的单机协作者使用。在同一台主机共享**同一份** SQLite 文件。用原授权定义整数单位，例如 CPU 分钟。不要为新聊天、切换模式或重试另开账本、改任务 ID 或重置额度。

## 在空目录演练

从包根执行，使用新的演示库和虚构设备。例中两个调用模拟不同的接续来源，工具不会启动进程或调用模型。

```text
python tools/reservations.py demo.sqlite init study 10
python tools/reservations.py demo.sqlite reserve study A synthetic-slot 6 --dispatch-once legacy-goal
python tools/reservations.py demo.sqlite reserve study A synthetic-slot 6 --dispatch-once persistent
python tools/reservations.py demo.sqlite status
python tools/reservations.py demo.sqlite finish study A 4
```

`--dispatch-once` 接受 `persistent`、`legacy-goal` 或 `manual`，仅标明本次请求的来源。支持别名的宿主即使输入 `/goal` 也按实际 Persistent 模式处理。唯一键始终是 `(campaign, job)`。首次与重放使用同一事务规则。

| 调用结果 | 允许的下一步 |
|---|---|
| 退出 0 且 JSON 的 `dispatch` 为 `true` | 首次取得预约。只有当前负责人核实授权、资源和既有作业后才可提交一次，保存作业 ID。 |
| 退出 3 且 `dispatch` 为 `false` | 同一预约已存在。复用原句柄或核实提交状态，禁止再派。 |
| 参数冲突、余额不足、已结算、其他错误或未收到可靠结果 | 不派发。保留未决预约，向原执行层查证。 |

普通 `reserve` 兼容旧接口，首次和同参重试都返回 0。旧调用方应检查 `reservation` 为 `new`，或使用上面的显式选项。只看退出码会误发。预约提交与外部作业启动是两个动作，崩溃时可能只完成前者。核对真实进程、原始回执和检查点，未确认结束不释放。

`finish` 只在作业确已结束后按实际用量结算。同用量重复结算幂等，超支照实入账，影响后续余额。跨项目同一设备名只能有一个有效预约。账本仅适用于可信协作者，不能探测宿主模式、验证权限、协调跨机任务、测量 GPU 用量或强制终止进程。它防止合作调用方重复取得派发许可，无法保证外部服务恰好执行一次。
