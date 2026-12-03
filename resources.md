# 协作预约与预算

同一台主机的合作任务使用同一个本地 SQLite 文件。由项目负责人把已有授权换成整数额度，例如训练步或 GPU 分钟。设备名应采用团队约定的唯一标识。正式训练仍须由负责人核实实际占用、启动进程并保存作业 ID。已有集群调度器的项目直接使用其预约和回执。

在空目录中试用。下面用 10 个预算单位示范；执行前将工具路径指向发布包。

```text
python tools/reservations.py demo.sqlite init study 10
python tools/reservations.py demo.sqlite reserve study A local-gpu0 6
python tools/reservations.py demo.sqlite status
python tools/reservations.py demo.sqlite finish study A 4
```

`reserve` 在事务中检查额度和设备占用；跨任务同设备只能保留一个有效预约。原参数重试返回已有预约。程序崩溃后预约保留，负责人先通过 status、真实进程和检查点核对，再决定继续观察或登记实际消耗。finish 应在作业确已结束后执行，再次记录相同用量是幂等操作。若实际超额，按实际数入账；后续预约按更新的余额判定。每一项目共享同一文件才具有跨项目互斥效果。数据库仅供可信合作者；需要账户鉴权、强制终止、跨主机协调或真实 GPU 用量监控时，使用已有调度系统。示例和验收全程使用虚构设备名。
