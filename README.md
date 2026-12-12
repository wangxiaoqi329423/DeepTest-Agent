# DeepTest-Agent

公开复现包：源码、依赖、传统基线、单轮与三轮测试结果、缺陷见证与离线核验材料。实验中的本机用户路径已匿名化，校验清单对应本公开快照。文中短提交号指原始本地开发历史。

[课程论文 PDF](reports/final_submission/DeepTest-Agent.pdf) · [传统方法基线实测](reports/final_submission/baseline/observed/score.json) · [单轮与多轮对照](reports/final_evaluation/comparison.csv) · [失败案例](reports/final_evaluation/cases.md)

支持 DeepSeek 源码分析、Pytest 生成、WASI 隔离执行及多轮反馈。原有单轮测试和基础工具仍可单独使用。

## 怎样给 Agent 下达任务？

DeepTest-Agent 采用命令行交互，每条命令启动一次独立任务。当前版本没有连续聊天窗口。本文所说的“多轮反馈”指 Agent 读取上一轮 Pytest 的执行结果，再决定下一轮补哪些测试；运行期间无需用户逐轮回复。

在项目根目录打开 PowerShell。首次使用在线功能，请先完成[环境安装](#本地启动)和 [DeepSeek 配置](#配置和验证-deepseek)。下面两种在线任务都会使用自己的 API 额度。

**让 Agent 现场测试项目。** 指定项目和轮数上限后，Agent 扫描源码、调用模型制定计划、生成并执行 Pytest，再根据结果追加用例。终端返回本次统计与报告目录；打开该目录下的 `report.md` 可阅读逐轮结果。

```powershell
.\.venv\Scripts\python.exe main.py auto-test --project workspace/demo_project --max-iterations 3
```

**用自然语言提一个分析问题。** 把问题写在引号内，指定要分析的源码。该命令返回一次分析结果；再次提问会开启新任务。需要实际执行测试时，使用上面的 `auto-test`。

```powershell
.\.venv\Scripts\python.exe main.py analyze "mean 在哪些边界输入上最容易算错？请说明理由。" --project workspace/demo_project --file example.py
```

## 一键离线演示：复验论文中的 28 个输入

`demo.ps1` 使用已归档的测试计划，在本机重新执行 Pytest 并核对结果。要观察 DeepSeek 现场生成新用例，请使用上面的 `auto-test`。

准备 64 位 Windows 和 Python 3.11 或以上版本，在 PowerShell 中进入仓库根目录，运行：

```powershell
.\demo.ps1
```

脚本创建虚拟环境并安装[项目依赖](requirements.txt)，核验历史记录，然后在 WASI 中重新执行两版测试。首次安装需要联网，演示无需 DeepSeek API Key。可用 `.\demo.ps1 -Python 'C:\Python314\python.exe'` 指定已安装的 Python 解释器。

演示任务是复核均值、空白归一化、保序去重三个函数的测试预期。脚本保留 28 个输入，运行组合缺陷版、正确版和五个单缺陷版，逐项比对归档中的检出编号与失败数量。预期可见下列结果，每次新生成的代码、日志和评分保存在 `reports/demo-*/`。

```text
original: 28 cases, 3/5 defects, 10 failures on reference
reviewed: 28 cases, 5/5 defects, 8 failures on reference
```

## 实验与评分证据

| 加分项 | 实现与实测结果 | 复查入口 |
|---|---|---|
| 复现便利与成果展示（1 分） | 一条命令从安装依赖到实际运行、结果比对和保存日志。 | [演示脚本](demo.ps1) · [提交版论文](reports/final_submission/DeepTest-Agent.pdf) |
| 有针对性的对比或消融实验（4 分） | 传统方法基线之外，三对实验固定源码、七个起始用例、模型和预算。每组调用一次、新增三个用例，仅反馈组额外获得执行结果。两组各对检出数相同（3、3、4），前两对的缺陷编号不同。 | [对照协议](reports/final_submission/supplement/responses/protocol.json) · [逐组结果](reports/final_submission/supplement/compare/summary.json) |
| 测试有效性验证（3 分） | 五个已知功能缺陷逐个计分。同一断言须在组合缺陷版失败、正确版通过、对应单缺陷版失败。历史三轮 Agent 检出 DT-002、DT-003、DT-005。 | [缺陷清单](experiments/demo_defects.json) · [评分器](experiments/evaluator.py) · [逐缺陷见证](reports/final_submission/supplement/repair/original/score.json) |
| 失败分析与针对性改进（2 分） | 两条边界断言照抄了错误实现。契约复核改正空列表均值和空串归一化的预期，补检 DT-001、DT-004。这是对已知问题的定向修复验证。 | [复核实现](experiments/paired_study.py) · [两条断言的修改记录](reports/final_submission/supplement/repair/changes.json) · [前后对照](reports/final_submission/supplement/repair/summary.json) |

## 补充实验与复验

[三对同预算反馈实验与契约复核实验](reports/final_submission/supplement/README.md)附有模型回复、生成的测试、WASI 执行日志和逐缺陷见证。在项目根目录运行 `python experiments/audit_supplement.py` 可离线核验全部新增结果。

## 第三阶段：自主测试与缺陷实验

```powershell
.\.venv\Scripts\python main.py auto-test --project workspace/demo_project --max-iterations 3
```

默认最多三轮，`--max-iterations` 接受正整数。对内置演示目录运行此命令时，控制器在本次报告的工作副本上植入五个预定义的功能缺陷。原始 `workspace/demo_project/example.py` 用作正确对照。对其他项目运行时直接测试源码副本，缺陷检出率记为不适用。

首轮通过 AST 核对源码分析并建立初始计划。以后每轮沿用同一源码分析快照，根据上轮的测试代码、契约、Pytest 结果和错误详情提出新输入。反馈逐条标明失败类型、理由及疑似缺陷，另存盲区、建议、下一步和置信度。历史断言始终保留。相同文件、函数和规范化输入只执行一份；改变说明、类别或预期不会替换原用例。已接受的测试每轮累计重跑。达到轮数上限、没有新测试，或配置、模型校验、隔离执行异常均会留下终止原因。

缺陷清单位于 `experiments/demo_defects.json`，保存编号、契约、错误替换、缺陷类型和验证方法。模型只看到被测副本和本轮测试证据。迭代结束后，独立评分器用同一组输入和预期运行正确版本和五个单缺陷版本。某用例在实际被测副本失败、正确版本通过、相应单缺陷版本失败时，才为该缺陷计一次检出。同一缺陷的多个见证用例仍只计一个。正确版本上的失败另行列出，供核对测试预期。

| 实验文件 | 用途 |
| --- | --- |
| `reports/auto-*/round-NNN/` | 本轮源码快照、分析、调整理由、候选及重复用例、累计计划、生成代码、Pytest 原始日志、结果、反馈 |
| `evaluation/` | 评分专用的参考版、各单缺陷版、计划、独立执行日志及结果 |
| `defects.json` | 缺陷总数、检出数、未检出数、比率、见证用例与首次观测轮次 |
| `api_calls.json` | 实际 HTTP 请求的时间、轮次和阶段，含失败请求 |
| `report.md`、`result.json` | 实验摘要及机器可读统计，含总耗时和终止原因 |

每个已执行轮次及评分目录都可用现有 `test --replay` 离线复验。将下面的目录替换成本机实验路径：

```powershell
.\.venv\Scripts\python main.py test --replay reports/<实验编号>/round-002
.\.venv\Scripts\python main.py test --replay reports/<实验编号>/evaluation
```

`auto-test` 退出码 0 表示实验完成，断言失败保留在报告中；运行异常返回 1。`test --replay` 沿用单轮模式的退出码，复现断言失败时返回 1。标准宿主回归命令为 `python -m pytest -q`。模型用例和评分用例均在第二阶段的只读 WASI 来宾中执行。

### 第三阶段实测

实验 `auto-20261208T093653Z-a06c5073` 使用本机配置的 DeepSeek 模型。下表的通过与失败均来自被测副本上的真实 Pytest 执行。

| 轮次 | 新增 | 过滤重复 | 累计 | 通过 | 失败 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 22 | 0 | 22 | 22 | 0 |
| 2 | 3 | 0 | 25 | 22 | 3 |
| 3 | 3 | 0 | 28 | 23 | 5 |

首轮部分预期复现了错误实现。第二轮根据契约加入非整数均值、制表符和非升序列表，三项均触发失败。第三轮加入含换行的字符串、带负数的重复列表和负数均值，保留了第二轮的所有失败断言。第一轮和第三轮已分别通过离线复验重现。

独立对照确认 **3/5，检出率 60%**。DT-002（均值截断）、DT-003（空白字符处理）、DT-005（去重顺序）均在第二轮首次检出。DT-001（空列表均值应抛异常）、DT-004（空字符串应返回空串）未取得有效见证。28 条测试中有 10 条在正确参考版本上也失败，反映模型预期仍需核查。成功实验共请求 API 5 次，用时 452.069 秒，因达到三轮上限结束。

此前的 `auto-20261208T093224Z-3df479f4` 在模型把测试文件误填为被测路径后停止，实际发出 3 次 API 请求，独立保留中止记录。最终版本对这种误填仅允许按已分析函数唯一对应到源码，歧义会被拒绝。两次运行合计 8 次请求。

回归命令 `python -m pytest -q` 得到 **24 passed**，包含前两阶段的全部 16 项。新增测试验证轮数上限、重复提议停止、失败断言保留、目标文件校正、隔离异常停止和独立评分。评分器校准使用人工编写的五个阳性对照和一个故意错误的预期，前五项分别识别各自的缺陷，最后一项因正确版本也失败而被排除。校准数据单独统计。

## 对项目执行一次测试

在项目根目录运行。已有第一阶段虚拟环境时也需安装新增依赖。API 配置方式见下文。

```powershell
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python main.py test --project workspace/demo_project
```

Agent 复制扫描得到的 Python 源文件，按模块把源码发送给配置的 DeepSeek 端点。每个含目标函数的模块发起一次行为分析和一次计划请求。分析结果经严格字段校验，并与 AST 得到的函数名及参数逐一比对。计划覆盖正常、边界、异常、特殊输入，记录目标、实参及预期。生成器将计划转换为含有独立断言的 Pytest 函数，支持相等、近似相等和指定异常，语法检查通过后才交给执行器。

每次运行在 `reports/<实验编号>/` 新建记录。可用已归档的实验编号复验，复验复用源码快照和计划，不消耗模型额度。

```powershell
.\.venv\Scripts\python main.py test --replay reports/20261208T090120Z-df0a09e781
```

| 归档文件 | 内容 |
| --- | --- |
| `scan.json`、`work/source/` | 扫描清单和本次使用的源码副本 |
| `analysis.json`、`plan.json` | 各文件的函数分析与逐项测试计划 |
| `work/generated/test_generated.py` | 实际执行的测试源码，函数名中的序号对应计划顺序 |
| `stdout.log`、`stderr.log`、`process.json` | 来宾原始输出、错误输出、退出码、超限或截断标志 |
| `result.json` | 开始和结束时间、总耗时、执行阶段、用例统计、失败名称和错误详情 |

命令成功退出码为 0。断言失败、收集错误、模型或执行器错误返回 1；Pytest 自身的退出码单独记录。中途失败时保留已完成的产物和出错阶段。报告和源码快照默认仅存在本地。

### 执行边界

执行器启动独立的宿主子进程，通过 WASI 运行 CPython 和真正的 Pytest。来宾只读访问工作副本、来宾标准库和打包的测试依赖，无宿主网络、系统命令和原项目写权限。来宾执行限时 30 秒、内存上限 512 MiB、每个输出流上限 2 MiB；宿主子进程总限时 180 秒，包含运行时初始化。隔离不可用时停止，保留归档供人工审核。普通回归测试的收集范围限定在 `tests/`。

当前测试对象为可导入模块中的同步顶层函数，输入和预期值使用 JSON 数据。项目如依赖原生扩展、外部服务或额外资源文件，需要相应的测试环境；缺失依赖会体现在收集或执行错误中。

### 本机验收记录

| 验收项 | 实测结果 |
| --- | --- |
| 真实模型端到端实验 `20261208T090120Z-df0a09e781` | 识别 mean、normalize_spaces、unique_in_order。正常 3 项、边界 6 项、异常 3 项、特殊 3 项；15 项全部通过。Pytest 用时 0.506 秒，端到端 140.422 秒 |
| 离线复验 `20261208T090414Z-a637b60819` | 从同一份源码和计划重新生成并执行，15 项全部通过 |
| 失败解析对照 | 对 `twice(2)` 分别断言 4 和 5，真实 Pytest 返回 1；解析到 1 项通过、1 项失败及失败断言。错误预期仅用于验证结果解析 |
| 项目自身回归 | `python -m pytest -q` 得到 16 passed，包含第一阶段全部 12 项；`python -m pip check` 通过 |

## 本地启动

在项目根目录打开 PowerShell。已有虚拟环境时直接执行最后两行。首次安装需要 Python 3.11 或更高版本。

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python main.py scan
.\.venv\Scripts\python main.py read example.py
```

这两个命令默认使用 `workspace/demo_project`，也接受 `--project 目录`。扫描结果提供相对目录、全部文件、Python 文件及两类计数。读取命令接受项目内的相对路径，每个文件最多 256 KiB。

## 配置和验证 DeepSeek

若根目录尚无 `.env`，执行 `Copy-Item .env.example .env`。用编辑器填写下列配置，保存为 UTF-8。进程环境变量优先于文件中的同名值。

| 变量 | 填写内容 |
| --- | --- |
| DEEPSEEK_API_KEY | 账户提供的真实 Key，只保存在本地 |
| DEEPSEEK_BASE_URL | 账户对应的 HTTPS API 根地址 |
| DEEPSEEK_MODEL | 账户有权调用并支持 JSON 输出的模型 ID |

先填写前两项，然后运行下列第一条命令查看模型 ID。将选定 ID 写入 `DEEPSEEK_MODEL` 后执行第二条命令。如果端点无法列出模型，请向服务提供方确认 ID。模型名为空时，连通性检查只发起一次列表查询，然后提示填写。

```powershell
.\.venv\Scripts\python main.py models
.\.venv\Scripts\python main.py api-check
```

连通性检查发送一次模型请求，成功时输出含有三个条目的 `methods` 数组。程序校验名称互异且每项均含非空说明；配置、网络、服务或校验错误以退出码 1 结束。自动重试已关闭。

## 分析任务

```powershell
.\.venv\Scripts\python main.py analyze "分析三个函数的输入边界" --file example.py
```

此命令将任务、项目目录和文件清单发送至配置的 API。提供 `--file` 时还会发送指定文件源码。输出为含 `analysis` 字段的 JSON。当前流程到初步分析为止。

## 验收

```powershell
.\.venv\Scripts\python -m pip check
.\.venv\Scripts\python -m pytest -q --cov=agent --cov=tools --cov=config --cov=main --cov-report=term-missing
git check-ignore -v .env .venv/Scripts/python.exe reports/example.json
```

pytest 使用临时目录和内存 HTTP 响应测试工具以及 SDK 请求流程。真实 API 验证由 `api-check` 单独执行。

## 文件索引

| 路径 | 用途 |
| --- | --- |
| main.py | 命令行入口、命令分派、输出与退出码 |
| config.py | 配置读取、地址校验、统一业务异常 |
| requirements.txt | 运行与测试依赖及版本范围 |
| .env.example / .gitignore | 本地配置模板 / Git 忽略规则 |
| agent/controller.py | 对话历史、模型查询、JSON 校验、基础工具调度与 API 错误处理 |
| agent/prompts.py | 测试工程师角色、连通性检查和分析提示词 |
| tools/project_scanner.py | 枚举项目目录及文件并统计 Python 文件 |
| tools/file_reader.py | 校验路径、限制大小、按 Python 编码规则读取源码 |
| workspace/demo_project/example.py | 均值计算、空白归一化与列表保序去重 |
| reports/.gitkeep | 使 Git 保留报告目录 |
| tests/test_basic.py | 离线功能与边界测试 |
| agent/__init__.py、tools/__init__.py、tests/__init__.py | 对应 Python 包入口 |

