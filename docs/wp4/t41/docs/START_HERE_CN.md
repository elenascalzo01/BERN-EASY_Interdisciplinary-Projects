# 这份 T4.1 文件包怎样用

这次交付的不是另一份只有文字的 PDF，而是同一份研究的三个可用视图：CSV 方便查表，JSON 方便 Python 读取，Markdown 方便在 GitHub 上直接阅读。

## 1. 先弄清文件分类

打开 `data/file_catalogue.csv` 或 `docs/file_catalogue.md`。每行是一类文件在某种角色下的说明，包括用途、内部格式、来源、目录示例、使用阶段、产生者、适用条件及教程依据。

这里不是“我们已经下载了 56 个文件”。这是 56 个文件类型/角色条目；一个任务可能需要其中一部分，也可能同类需要很多实际文件。收到哪些真实文件，要另建任务 inventory。

## 2. 再看流程怎样连接

打开 `docs/workflow.md`。本次研究明确选择 INTRO 教程中的区域网处理，并把多日重复性、可选 SINEX 等单列。它不是已批准产品范围，也不是完整 RNX2SNX.PCF 的重建。

每个阶段都有输入 ID、程序、输出 ID、依赖和原文页码。例如 `S09` 使用 `rinex_observation` 等材料，运行程序为 RXOBV3，生成 `binary_observations`。到文件目录查相应 ID，就能看到文件用途和位置示例。

并不是每步都产生新文件名。有些步骤更新同一类观测或生成报告，因此输出列表为空时看 notes，不要误解为该程序什么都不做。共享一般文件和可选输入不全部展开为运行命令。

## 3. 分清三种依据

| 标识 | 含义 |
| --- | --- |
| `tutorial_fact` | 有教程出处的文件/程序关系 |
| `package_research_choice` | 为本文件包选定的研究对象，不代表团队批准 |
| `proposal_pending_team_review` | 提议的项目接口，尚待队友确认 |
| `pending_team_confirmation` | 项目范围、路径、策略或责任边界尚未决定 |
| `user_confirmed_scope` | 用户明确提出的 T4.1 交付范围，不冒充团队决定 |

没有收到团队审批证据，因此已批准团队决定列表为空。不能为了让表格完整而虚构“大家已经同意”。

## 4. 交给队友时传哪些内容

打开 `docs/handoff.md` 和 `data/handoff_contract.json`。重点是任务参数、输入清单、文件实际位置、原件/副本来源、检查结果和待解决项。先和 B2、B4、B5 负责人统一字段，再实现。

`examples/handoff_example.json` 只是展示形状，所有文件都是未检查；它没有真实数据，没有假装通过。里面两个站的请求也不等于一个已配置好参考约束的两站网络任务。

## 5. 用 Python 查询并检查

在文件包根目录执行 `python scripts/read_map.py validate`，检查 ID、来源页码、依赖循环和表格一致性。再用 `file rinex_observation` 或 `step S09` 查询。

这个 Python 工具不会读取实际 RINEX，不会启动 Bernese，不会生成 PCF。它检查的是你的“研究地图有没有引用错误”，不是“GNSS 数据有没有科学问题”。

## 6. 上传 GitHub

解压后将整个 `bern_easy_t41` 文件夹放到团队约定位置。优先让队友看 README、流程说明和数据表，不必先读完所有 PDF。提交时说明这是 T4.1 研究基线待审稿；T4.2 变量模板和 T4.3 实际配置/运行是后续任务。

在项目仓库中，本文件包位于 `docs/wp4/t41/`。
