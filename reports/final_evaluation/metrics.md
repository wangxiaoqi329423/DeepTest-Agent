# 指标字典

CSV 空单元格与 JSON null 表示未测量或未定义，比例以 0～1 保存。A 组由使用者确认无已记录的本人手写实验，人工用例数、人时与效果均缺测。

| 字段 | 算法、单位及分母 | 来源 |
|---|---|---|
| cases、executed | 最终累计计划条数 N；各轮组合缺陷版收集数之和。后者包含重跑 | 各轮 plan.json、result.json、stdout.log 的 DEEPTEST_EVENTS |
| detected、missed | 对同一用例要求组合版失败、参考版通过、相应单缺陷版失败。按缺陷 ID 去重得 D，漏检为 5−D | 五条植入清单、各轮与 evaluation 的逐项结果，核对 defects.json |
| detection_rate、miss_rate | D/5、(5−D)/5。一个已知缺陷占 20 个百分点 | 同上 |
| valid、wrong | N 条中参考版通过、失败的条数；有效率为 valid/N。本资料把与参考实现不一致作为错误预期的操作性判定 | evaluation/result.json 中 reference 的执行，核对 reference_failures |
| witness_tests | 至少见证一个确认缺陷的不同用例数。有效但无见证数为 valid−witness_tests | 三方实际执行 |
| duplicates、duplicate_rate | 各轮被去重候选数 R，重复率为 R/(N+R)。跨轮重新执行旧例单列于 executed | proposals.json、duplicates.json、各轮 new |
| pytest_seconds | 各轮目标来宾 Pytest 计时之和，单位秒，含收集。独立评分与环境启动不计入 | 各轮事件 seconds、result.json 的 pytest_seconds |
| scoring_seconds | 参考版与五个单缺陷版共 6N 项独立评分的来宾 Pytest 秒数 | evaluation/result.json 与原始日志 |
| elapsed_seconds | 单次实验自开始到统计结束的墙钟秒数，含模型等待、生成、WASI 初始化、重跑与评分。已包含前两类时间 | 顶层 result.json |
| api_calls | 按 HTTP 请求日志逐条计数，包括最终轮反馈。早期第二阶段缺少请求日志 | api_calls.json，核对顶层结果 |
| seconds_per_defect、calls_per_defect | elapsed_seconds/D、api_calls/D。D 为零时未定义。表示本次平均发现成本 | 前述墙钟、调用与得分 |
| money_per_defect、human_minutes | 金额需实付费用/D；人时需参与者实测。账单、token 消耗和人工计时均缺失 | 不以 API 次数推估费用，不以机器时间代替人时 |
| combined_false_alarms（JSON） | 组合版失败且参考版也失败的测试名称。数量/组合版失败数描述被参考版否决的警报比例，分母为零时未定义 | 最后一轮与评价矩阵。参考版自身的失败数另列 wrong |

预算敏感性检查取两组最终计划的前 min(N_B,N_C) 项，按同样的三方判据重算见证。此检查只统一用例条数，无法统一输入难度、生成随机性或推理预算。C 第一轮是同一次实验中的纵向基线，不作为独立的 B 样本。

未测量目标代码的语句或分支覆盖率。未标注真实软件中的所有缺陷，也未设置足够的阴性产品样本以估计一般化的缺陷级假阳性率。
