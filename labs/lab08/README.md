# 实验 08 · 数据治理与可信发布

基于教师 BDP 7ffdf1ebc71a62693eabb6f548687194d132135d。在本人已完成 01 至 07 的课程目录中运行，使用 Windows、Python 3.12、课程依赖与本人登记信息。保持冻结代码的实际路径、换行和哈希。首次运行前按手册独立完成预测。

## 版本与目录

- 基线提交 fbabe88a7b0b1c63c46a16d2f5633ad182e64534 保留八项检查。先运行基线，将 outputs/lab08/release_checks.json 和配套原生记录归档。前序检索和服务改动见 previous.diff。
- 本版保留基线并加入 silver_lineage。本人提供核对逻辑、修正返回值和审查状态筛选。Codex 协助接入、构建临时测试和归档。governance.diff 仅供比对，本版本不重复打补丁。
- 仅将本目录置于课程根目录下的 labs/lab08，并在已保存原版后使用对应版本的 coursekit/governance.py。不要覆盖本人前序数据、冻结文件或个人源码。

## PowerShell 复现

每条命令结束检查退出码，发生未预期的失败先保留原始记录。切换版本后重新设置工作目录和下列环境。

```powershell
$env:PYTHONUTF8='1'
$env:PYTHONPATH=(Get-Location).Path
$p='.\.venv\Scripts\python.exe'
& $p -m coursekit identity --student-id (Read-Host '本人学号') --lab 08 --stage start
& $p -m coursekit capture --lab 08 --stage inventory -- $p labs/lab08/inventory.py
& $p -m coursekit lab08
& $p -m coursekit capture --lab 08 --stage probe-block-01 -- $p labs/lab08/evidence_probe_01.py
```

以下命令适用于扩展版。临时目录试验不会回写主文档或主 Parquet。

```powershell
$env:BDP_EXPERIMENT_ID='07'
& $p -m coursekit capture --lab 08 --stage cache-restart -- $p labs/lab08/cache_restart.py
& $p -m coursekit capture --lab 08 --stage silver-variation -- $p labs/lab08/lineage_test.py
& $p -m coursekit capture --lab 08 --stage status-compare -- $p labs/lab08/quarantine_probe.py
```

inventory.py 记录输入摘要。手册第 6.1 节探针验证旧索引失效与恢复。缓存测试在两个新进程直接调用服务函数，内层响应沿用 07，外层 capture 记录 08。失配试验捕获预期异常后恢复副本并重新调用本人函数。状态试验只检索固定标记，无工具执行。原始 JSON、HTML 和个人信息仅在本地保留。
