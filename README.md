# DeepTest-Agent

DeepTest-Agent 是一个用 DeepSeek 为 Python 函数生成并运行 Pytest 用例的命令行工具。给它一个项目目录，它会分析函数签名和源码，制定测试计划，在 WASI 隔离环境中执行断言，再根据执行结果补充用例。每轮的计划、测试代码、失败详情和调整理由都可在本地报告中查看。

## 先跑一个例子

在 64 位 Windows 上安装 Python 3.11 或更高版本，进入仓库根目录，在 PowerShell 中运行：

```powershell
.\demo.ps1
```

脚本自动创建虚拟环境、安装依赖，并重新执行一组已归档的测试。首次安装需要联网，复验无需 API Key。演示固定 28 个输入，比较两版断言对同一批缺陷的检出能力。终端最后会显示：

```text
original: 28 cases, 3/5 defects, 10 failures on reference
reviewed: 28 cases, 5/5 defects, 8 failures on reference
```

例如，原测试认为 `mean([])` 应返回 `0.0`，而函数文档约定空列表应抛出 `ValueError`。改正这条断言后，它在正确实现上通过，在含有空列表处理缺陷的版本上失败。每次演示生成的代码、日志和结果都保存在新的 `reports/demo-*/` 目录中。

## 用 DeepSeek 测试项目

在线模式会把被测 Python 源码发送到配置的 DeepSeek 端点，并使用账户的 API 额度。

1. 如果尚未运行演示，先创建环境并安装依赖。

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. 如果根目录还没有 `.env`，从模板创建它：

   ```powershell
   Copy-Item .env.example .env
   ```

   填写 `DEEPSEEK_API_KEY` 和 `DEEPSEEK_BASE_URL`。运行下面的命令查看账户可用模型，将实际模型 ID 写入 `DEEPSEEK_MODEL`。配置示例见 [.env.example](.env.example)。

   ```powershell
   .\.venv\Scripts\python.exe main.py models
   ```

3. 指定项目目录和最大轮数，开始一次自主测试：

   ```powershell
   .\.venv\Scripts\python.exe main.py auto-test --project workspace/demo_project --max-iterations 3
   ```

   对内置演示目录，程序会在工作副本中植入五个已知缺陷；要测试自己的代码，把 `--project` 换成对应目录。终端输出本次报告路径。打开其中的 `report.md` 查看摘要，或进入 `round-001/` 查看首轮生成的断言和 Pytest 日志。

### 交互方式

每条命令启动一个独立任务。`auto-test` 的多轮反馈发生在 Agent 和测试执行器之间。想用自然语言询问源码时，可运行 `analyze`；每次提问独立处理。

```powershell
.\.venv\Scripts\python.exe main.py analyze "mean 在哪些边界输入上容易算错？" --project workspace/demo_project --file example.py
```

| 命令 | 用途 |
|---|---|
| `scan`、`read` | 在本地列出项目文件或读取指定源码 |
| `api-check` | 通过一次结构化输出请求验证模型连通性 |
| `test --project 目录` | 生成并执行一轮测试 |
| `auto-test --project 目录` | 根据上一轮的结果追加用例，默认最多三轮 |
| `test --replay 报告目录` | 使用归档的源码快照和计划重新执行测试 |

## 运行机制与适用范围

控制器用 Python AST 核对模型识别的函数签名，再将结构化计划转换为相等断言、近似比较或异常检查。每轮保留已有断言，按函数及输入去重。达到轮数上限、没有有效的新用例或遇到执行异常时，控制器记录终止原因。[迭代控制器](agent/iteration_controller.py) · [用例生成器](agent/test_generator.py)

当前支持可导入模块中的同步顶层函数，输入和预期使用 JSON 可表示的值。Pytest 在独立 WASI 子进程中运行，来宾只读访问工作副本和测试依赖，执行限时 30 秒，内存上限 512 MiB。依赖外部服务、原生扩展或额外资源文件的项目可能出现收集或执行错误。[执行器](tools/test_runner.py) · [隔离配置](tools/wasi_worker.py)

## 实验结果

演示项目包含均值计算、空白归一化和保序去重三个函数。一次缺陷检出需要同一条断言在组合缺陷版失败、在正确参考版通过，并在对应的单缺陷版失败。[演示源码](workspace/demo_project/example.py) · [缺陷定义](experiments/demo_defects.json)

| 实验问题 | 观测结果 |
|---|---|
| 迭代生成的用例能发现哪些缺陷？ | 一次三轮运行生成 28 条不同用例，检出均值截断、空白处理和去重次序三个缺陷。一次独立单轮运行生成 19 条，检出 0/5。两次运行的预算不同。[实验数据](reports/final_evaluation/comparison.csv) |
| 同样的预算下，执行反馈有何影响？ | 三对实验均从 7 条用例出发，每组调用模型一次并新增 3 条。每对的检出数量相同，依次为 3/5、3/5、4/5；前两对检出的缺陷编号不同。[逐组结果](reports/final_submission/supplement/compare/summary.json) |
| 修订错误预期能补检哪些缺陷？ | 对空列表均值和空串归一化应用两条已知契约后，固定的 28 条用例补检 DT-001 和 DT-004，参考版失败数从 10 降至 8。该结果只验证了这两项定向修订。[断言差异](reports/final_submission/supplement/repair/changes.json) · [前后对照](reports/final_submission/supplement/repair/summary.json) |

进一步阅读：[技术报告 PDF](reports/final_submission/DeepTest-Agent.pdf) · [传统方法基线](reports/final_submission/baseline/observed/score.json) · [反馈对照与契约复核的复验步骤](reports/final_submission/supplement/README.md)

## 开发与验证

在已安装依赖的环境中运行项目测试，或独立核验归档结果：

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -X utf8 reports/final_evaluation/audit.py
.\.venv\Scripts\python.exe -X utf8 experiments/audit_supplement.py
```
