# 实验六：证据选择与开发阶段故障对照

课程来源：https://gitee.com/ryukinkou/BDP.git ，参考commit `7ffdf1ebc71a62693eabb6f548687194d132135d`。

核心修改位于根目录`coursekit/intelligence.py`的`answer()`：回答门控通过后保留第一条命中，仅当第二条存在且其`lexical_cosine >= 0.15`时纳入第二条。检索Top-3保持不变，第三条不进入最终摘录。回答门控阈值仍为0.13，K=3。摘录路径不调用LLM。

核心Python由学生在对话中提交，助手只整理聊天转义、插入对应缩进并应用；核验与故障探针由助手编写及运行。`changes/`保留修改前完整源码与局部diff，根目录源码为修改后实现。原始预测、人工核验、个人身份与运行证据仅保留在本地提交包。

## 本地复现

先按课程手册在同一BDP数据根准备真实前序产物和词法索引，使用自己的学号登记。不要在缺少上游数据时复制他人结果或编辑manifest绕过校验。

```powershell
$env:PYTHONUTF8 = '1'
$env:PYTHONPATH = (Get-Location).Path
$studentId = Read-Host '请输入本人学号'
.\.venv\Scripts\python.exe -m coursekit identity --student-id $studentId --lab 06 --stage start
.\.venv\Scripts\python.exe -m coursekit lab06 --split dev --generator extractive
.\.venv\Scripts\python.exe -m coursekit capture --lab 06 --stage gate-failure -- .\.venv\Scripts\python.exe labs/lab06/failure_probe.py gate-failure
.\.venv\Scripts\python.exe -m coursekit capture --lab 06 --stage gate-recovery -- .\.venv\Scripts\python.exe labs/lab06/failure_probe.py gate-recovery
.\.venv\Scripts\python.exe -m coursekit capture --lab 06 --stage selection-failure -- .\.venv\Scripts\python.exe labs/lab06/failure_probe.py selection-failure
.\.venv\Scripts\python.exe -m pytest tests/test_intelligence.py -q
```

`gate-failure`在门控0.13下记录近义配额问题的拒答；`gate-recovery`仅对开发探针传入0.12并复查三道dev负例，不修改最终默认值。`selection-failure`只在独立加载的副本中将第二来源阈值改为0.25，保留原始Top-3与最终摘录以区分检索命中和选择遗漏，不修改根目录实现。这些是正常返回的质量失败，不伪造异常退出。

`find_dev_variant.py`只搜索预先列出的开发问法以定位门控边界，不使用test调参。首次实验的修改前后dev完整输出保留于本地提交包；不要在当前修改后源码上运行并冒称是修改前基线。

完成本人预测、手算、原文核验以及所有dev对照后，再按手册先freeze后test。冻结后修改代码、参数、题集或索引必须重新冻结并评价；已看过test时应标记为回归验证。这里不上传报告、截图、数据、身份、环境或模型权重。
