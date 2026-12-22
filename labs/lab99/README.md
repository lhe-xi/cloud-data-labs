# 云服务用量对账 · 项目 99

网络重试使同一事件重复抵达时，看板会多计多少请求和输入 token？本机 HTTP 服务依次接收日志，按服务返回 [请求数, 输入 token 总数]。计入所有状态，仅处理教师生成器定义的可信合成数据。

在本目录用 Python 3.12 运行 `python -B compare.py --out result.json`。仅依赖标准库，选择一个不存在的输出文件。程序临时生成种子 99 的日志，绑定本机回环随机端口，逐组执行后自动关闭。也可先用 `python generate.py --out logs` 保存样例，再用 `python -B compare.py --inputs logs --out check.json` 复验。

- generate.py 为[课程仓库](https://gitee.com/ryukinkou/BDP/tree/259762bdfc87d04f89f61765610f2e232e215402/99.%20课程大作业/附件)的生成样例日志.py 原件，仅更改文件名。
- policy.py 的 accept 为个人实现，按 event_id 判断是否首次到达。service.py 按实例保存跨批集合，在更新聚合前调用它。
- compare.py 对正常和重放输入各运行开关两种策略，每批至多 500 条。用 SQLite 对正常日志和重发尾段分组，验证分服务结果、重放差额、空输入和批内及跨批重复。校验不符会报错。
- 仅适用于单实例、单写入者、相同编号对应相同内容的受控测试。重启丢失集合，多副本之间不共享状态。

AI 辅助编写服务和测试、运行核验及整理说明。
