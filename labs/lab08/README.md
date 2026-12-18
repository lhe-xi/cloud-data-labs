# 实验 08 · 基线核验与旧索引恢复

对应教师 BDP 的 7ffdf1ebc71a62693eabb6f548687194d132135d。使用 Windows、Python 3.12 和课程虚拟环境。先在同一工作区完成实验 01 至 07，保留登记身份、冻结评价、当前 SQLite 运行及 HTTP 记录。请先完成手册规定的独立预测。运行前另存已有实验八输出，每次基线会写入同一路径。

在课程根目录的 PowerShell 中执行以下命令。

```powershell
$env:PYTHONUTF8='1'
$env:PYTHONPATH=(Get-Location).Path
$p='.\.venv\Scripts\python.exe'
& $p -m coursekit identity --student-id (Read-Host '本人学号') --lab 08 --stage start
& $p -m coursekit capture --lab 08 --stage inventory -- $p labs/lab08/inventory.py
& $p -m coursekit lab08
& $p -m coursekit capture --lab 08 --stage probe-block-01 -- $p labs/lab08/evidence_probe_01.py
```

- inventory.py 由 Codex 辅助编写，读取上游报告身份并导出文件摘要，供逐份核对。它不参与发布门禁。
- evidence_probe_01.py 来自教师手册第 6.1 节。仅改变临时语料末尾字节，记录异常与重建后版本。预期异常被捕获，子进程成功退出表示复现实验完整执行。
- coursekit/governance.py 保留教师八项基线。此提交未包含独立第九项扩展或审核状态实验。previous.diff 只记录早先实验 05 至 07 的检索与服务改动，已包含在父版本，无需重复应用。

实际结果留在本地 outputs/lab08。证据中的学号、报告、截图、数据库和个人路径均不随本目录发布。

