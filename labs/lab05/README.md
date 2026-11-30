# 实验五 规则文档整理与可解释检索

本目录保存实验五基础词法路径的复现脚本。核心改动位于根目录 `coursekit/intelligence.py` 的 `search()` 候选过滤处：先限定有效可见性标签，再应用角色权限。public只可见public；internal可见public和internal；未知及缺失标签失效关闭。

课程来源：<https://gitee.com/ryukinkou/BDP.git>，核查版本 `7ffdf1ebc71a62693eabb6f548687194d132135d`。公共框架保留课程来源，局部修改与探针按各自用途归档。仓库只上传代码，不包含个人报告、截图、身份文件、实验数据及运行记录。

## 脚本

- `filter_probe.py`：正常public/internal、partner及缺失标签的观察输出。
- `verify_filter.py`：正常、partner、缺失、空字符串、null共10组权限契约，失败返回1。
- `observe.py`：BM25自拟查询、改写、角色对照和原文偏移核验。
- `fault_probe.py`：在outputs/lab05专属副本中追加空行，真实触发StaleIndexError；预期退出1。
- `recover_probe.py`：重建该副本索引，验证版本变化与恢复。
- `query_followup.py`：加入例外、豁免的运行后假设对照，不预设改善。
- `changes.diff`：课程基线与当前核心条件的差异。

## 复现

先按课程要求准备Python 3.12环境、依赖及实验04真实统计快照 `data/gold/realtime_service.json`。在仓库根目录运行，使用自己的学号登记：

```powershell
$env:PYTHONUTF8 = '1'
$env:PYTHONPATH = (Get-Location).Path
$studentId = Read-Host '请输入本人学号'
.\.venv\Scripts\python.exe -m coursekit identity --student-id $studentId --lab 05 --stage start
.\.venv\Scripts\python.exe -m coursekit lab05 --mode lexical
.\.venv\Scripts\python.exe -m coursekit capture --lab 05 --stage filter-contract -- .\.venv\Scripts\python.exe labs/lab05/verify_filter.py
.\.venv\Scripts\python.exe -m coursekit capture --lab 05 --stage bm25-query-comparison -- .\.venv\Scripts\python.exe labs/lab05/observe.py
.\.venv\Scripts\python.exe -m coursekit capture --lab 05 --stage stale-index-failure -- .\.venv\Scripts\python.exe labs/lab05/fault_probe.py
.\.venv\Scripts\python.exe -m coursekit capture --lab 05 --stage stale-index-recovered -- .\.venv\Scripts\python.exe labs/lab05/recover_probe.py
.\.venv\Scripts\python.exe -m coursekit capture --lab 05 --stage query-followup -- .\.venv\Scripts\python.exe labs/lab05/query_followup.py
```

权限变式只修改内存中的索引副本；旧索引故障脚本只修改专属输出副本。结果和原生身份JSON/HTML在本地生成，截图按课程规范另行取得。
