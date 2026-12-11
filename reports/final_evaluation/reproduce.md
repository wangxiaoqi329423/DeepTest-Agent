# 复验与人工组预案

## 核验已发布数字（无需 API Key）

在项目根目录使用现有虚拟环境。先运行：

~~~powershell
.\.venv\Scripts\python -X utf8 reports/final_evaluation/audit.py
~~~

脚本读取随 Git 提交的 evidence.zip 与 sha256.json。核对原始字节、源码替换、参考版本、计划生成出的测试代码、Pytest 事件和退出码，再重算见证、两组指标及预算截断结果，最后与 summary.json 一致性比较。请使用普通 Python 模式，以启用 assert 检查。

要将重新计算的结果输出到新目录：

~~~powershell
.\.venv\Scripts\python -X utf8 reports/final_evaluation/audit.py --export reports/recheck-final
~~~

figures.py 从本目录 summary.json 重绘五张图至 figures/。绘图采用 matplotlib，中文字体依次选择微软雅黑、Noto Sans CJK SC、黑体；不改变 Agent 运行依赖。CSV 为带 BOM 的 UTF-8，空值应保留为空。原始模型账单、人工耗时均无法通过离线复验还原。

## 真正重跑测试

本机已有对应 reports 归档。在新克隆中，应先将 evidence.zip 解压至空的 reports 暂存位置，再将需要的实验目录放入项目 reports，避免覆盖同名原始记录。使用 1bd1bd3 或本次仅含评估材料的提交，按 requirements.txt 安装依赖。以下命令在 WASI 中执行，对结果不匹配的断言返回退出码 1，各自创建新的运行记录。

~~~powershell
.\.venv\Scripts\python main.py test --replay reports/auto-20261208T095002Z-695c7235/round-001
.\.venv\Scripts\python main.py test --replay reports/auto-20261208T093653Z-a06c5073/round-003
.\.venv\Scripts\python main.py test --replay reports/auto-20261208T093653Z-a06c5073/evaluation
.\.venv\Scripts\python -m pytest -q
~~~

重新生成计划需要账户配置与真实 API 请求。在相同演示目录分别运行 auto-test --max-iterations 1 与 auto-test --max-iterations 3，可获得新样本。随机性、服务变动、CPU 负载和远端延迟意味着耗时及用例可能不同。若只需复验论文数字，请使用原始快照。

## A 组补测预案（未执行）

邀请未见缺陷清单、参考实现及 B/C 输出的参与者。提供与 Agent 相同的三个函数契约和组合缺陷版源码。预先约定最多 19 个不同输入；记录开始、暂停、恢复、结束时刻与净人分钟。锁定并标记手写 Pytest 文件的哈希、输入及预期，再在只读 WASI 工作副本运行。将同一套断言应用于正确版本和五个单缺陷版本，用相同的三方条件评分。记录放弃、重复及越界输入；如使用任何生成式辅助，应另设组别。当前执行器以生成的用例命名和源码路径为约定，人工套件需先核对导入和用例到编号的对应关系。禁止在主进程直接执行提交的测试代码。

论文中的两次 AI 运行未事前共享 19 项硬预算；上述共同数量只用于事后敏感性分析。完整方法比较还需要多位人工参与者、多次独立模型运行，以及不只一个被测项目。
