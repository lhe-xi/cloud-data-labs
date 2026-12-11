# 实验07：固定统计短语扩展

教师来源 https://gitee.com/ryukinkou/BDP.git ，参考commit 7ffdf1ebc71a62693eabb6f548687194d132135d。

在 coursekit/service.py 的 ask_payload() 精确白名单中仅新增“查看平台请求统计”。/ask 与 /stats 共用 stats_payload()，不经由HTTP转调；tool 固定为 service_stats，rows 读取实验04快照，索引用于版本校验。唯一最终diff见changes/service.diff。

核心代码由用户提供，助手按原行应用、编写探针并运行核验。基于同一词法索引真实HTTP对照：新短语 tool=service_stats，rows 与/stats逐字段一致；未支持短语“导出平台全部用户明细” tool=null，不执行统计工具。负例200不表示调用统计工具，也不保证自然语言拒答。6项服务回归测试通过。

本机复现：准备课程前序数据与本人身份，在BDP根目录启动 uvicorn coursekit.service:app --host 127.0.0.1 --port 8000；另一个终端执行 python labs/lab07/http_probe.py extension。探针会将核验记录写入本目录/工作记录；输入路径按课程BDP根目录布局。role仅为教学模拟，不是真实认证，不向公网开放。

报告、截图、身份、原始结果、个人分析、环境和数据仅本地保留。本仓库不包含模型权重或虚拟环境。
