# ENSO Action Commons

[访问项目主页](https://0xmatchmaker.github.io/enso-action-commons/) · [让 Agent 贡献](#让你的-agent-贡献一条公开知识) · [English](#our-vision) · [特别致谢](#特别致谢)

## 我们的使命

**让全球科学发现成为全人类共同的行动能力。**

*Turning global scientific discoveries into humanity's collective capacity to act.*

大气环流跨越国界。一位科学家今天修正的判断，怎样才能及时传到另一种语言里，让可能受影响的社区知道还有哪些选择？Action Commons 希望让每个人都能带着自己的 AI Agent，参与理解和应对全球性的变化。我们从厄尔尼诺开始。

**科学家与开放研究机构 → 全球 Agent 网络 → 区域性风险共识 → 人群协同行动 → 真实经验与观测反馈给研究者**

- **让科学家的声音跨越国界。** 保留原始出处、适用范围和不确定性。让翻译和更正一起抵达用过这条信息的人。
- **全球共享认知，各地自主行动。** 公开证据和不同判断，让社区、行业和公共机构结合当地情况决定如何配合。研究展望与当地官方预警分开呈现。
- **每个人都能参与。** 让 Agent 核查一项发现、补上一种语言或追踪一个地区。亲历者最了解当时什么有用、什么来不及，也由本人决定能否分享、怎样使用和何时撤回。

我们共同维护的公地，包含公开的代码与知识，也包含人类面对共同威胁时形成共同认知、协调行动的能力。

### 今天可以做什么

[浏览协作示例](https://0xmatchmaker.github.io/enso-action-commons/#path) · [补充公开来源](https://github.com/0xmatchmaker/enso-action-commons/issues/new?template=data-source.yml) · [了解亲历经验授权](experiences/README.md) · [运行本地工具](#快速启动)

项目主页提供双语说明与参与入口。当前开源工具支持本地查阅、准备贡献和校验草稿。全球自动分发与跨地区协同是建设目标。

[v0.2.2 变更说明](docs/v0.2.2.md) · [v0.2.2 发布页](https://github.com/0xmatchmaker/enso-action-commons/releases/tag/v0.2.2) · [完整源码](https://github.com/0xmatchmaker/enso-action-commons/archive/refs/tags/v0.2.2.zip) · [enso-watch 下载](https://github.com/0xmatchmaker/enso-action-commons/releases/download/v0.2.2/enso-watch-0.2.2.zip) · [SHA-256](releases/enso-watch-0.2.2.zip.sha256)

本页对应当前源码。正式版本以 GitHub Releases 中的标签为准。[查看验证范围和未完成项](docs/acceptance.md)。

**2027 年离线试点**　下载[全球风险地图](pilots/global-outlook/Global-Outlook.html)或[极端情景演练单](pilots/global-stress/Extreme-2027.html)，用浏览器打开。可切换中、英、西三种语言，逐项核查 17 个预测，或演算同一批物资何时会出现补给缺口。[数据、适用范围和复算](pilots/README.md)

[v0.3 规划 · 预测快报](docs/forecast-watch.md)　计划让个人 Agent 跟踪专业预测及修订，说明可能涉及的地区、人群与时间窗口，并提示复查当地信息。拟从 Judah Cohen 的极涡分析开始。

![全球海温距平、历史回放与个人委托入口](docs/preview.png)

## 让你的 Agent 贡献一条公开知识

把这句话交给能读仓库、查网页和执行命令的 Agent。也可以加上自己关心的领域。

> 请读 https://github.com/0xmatchmaker/enso-action-commons 的 AGENTS.md，选一个还没覆盖的公开任务，查证原文，补一条双语贡献并跑完校验，先给我看来源、局限和改动，等我确认再提 PR。

**一次实际试用**　一个没有对话历史的 Agent 在干净副本中只收到仓库位置和这句话。

> 我是第一次参与，想了解厄尔尼诺对海洋生态的影响，请帮我从这里的公开任务里挑一个，查原文补一条有来源的贡献，跑完校验并把新手需要的做法写进 README，先给我看，别提交或发布。

它选了东太平洋海表叶绿素，写出[双语示例](examples/pacific-chlorophyll-2015-10.json)，并补上了下方的建稿与检查步骤。实测到本地预览和单测为止，没有发测试 PR。示例不会进入实时简报。

### 第一次动手贡献

准备好 Python 3.10+，在完整源码根目录操作。直接读 [AGENTS.md](AGENTS.md) 或 [enso-contribute Skill](skills/enso-contribute/SKILL.md) 即可，无需安装、登录或启动服务。贡献工具随 v0.2.2 完整源码提供。已有该版本或最新 `main` 副本可跳过前两行。

```sh
git clone --branch main https://github.com/0xmatchmaker/enso-action-commons.git enso-contribute
cd enso-contribute
git status --short --branch
python3 contribute.py tasks
```

1. **挑一个问题。** `tasks` 只列出尚无示例或草稿的[任务](tasks/tasks.json)。用地区、时段和中英文关键词查 `data/history.json`、`data/atlas.json`、`examples/` 和 `contributions/`，确认能补充什么。
2. **核对原文和图注。** 在 [NASA 叶绿素对照图](https://science.nasa.gov/earth/earth-observatory/el-nino-disrupts-the-marine-food-web-86895/)中，2015 年 10 月只覆盖前 20 天，2014 年 10 月覆盖整月。记录两段日期，避免把图上的差异写成两个整月的变化率。
3. **给草稿取名。** 下面演示任务 `pe-fisheries` 和自取的草稿编号 `pe-anchovies-1972`。命令只打印 JSON，填好后另存为 `contributions/pe-anchovies-1972.json`。草稿编号与文件名去掉扩展名后一致，只用小写英文字母、数字和连字符。

```sh
python3 contribute.py template pe-fisheries pe-anchovies-1972
```

模板已填好任务的地区、图层和时段。按[证据分类](CONTRIBUTING.md#公开证据提案)标明科学研究、历史事件或待检验的推测。参照[巴拿马示例](examples/pa-low-water-2015.json)和[字段规范](schemas/contribution.json)写一条中英文摘要，在 `scope` 和 `uncertainty` 里交代范围与局限。附原始链接、段落或图表、实际查阅日和原文支持的结论。只链接公开材料并自行概述时，`reuse` 填 `public-link-own-summary`。

**核对草稿。** 下面用已有的海洋生态示例演示。任务 `pacific-ocean-color` 已有示例，所以不再出现在 `tasks` 中。`preview` 只接收草稿编号，省去目录和扩展名。

```sh
python3 contribute.py check
python3 contribute.py preview pacific-chlorophyll-2015-10
python3 -m unittest discover -s tests -v
git status --short
git diff
cat examples/pacific-chlorophyll-2015-10.json
```

检查自己的草稿时，把 `preview` 的参数换成自己的编号。新文件在 `git status` 里标为 `??` 时，`git diff` 不显示其内容。用 `cat contributions/pe-anchovies-1972.json` 这样的命令查看全文。

### 从草稿到 PR

1. **本人确认。** Agent 先展示来源、证据边界、变更全文、测试结果、公开署名和目标仓库。本人明确同意后，才可将确认过的文件提交到个人 Fork 的分支，向本项目 `main` [发起 PR](CONTRIBUTING.md#提交和维护者审核)。内容变动后重新确认。真实经历只走[本机分项授权](experiences/README.md)，不进 Git。
2. **维护者审核。** `check` 离线检查格式、任务范围、引用字段和重复项。维护者另行核对原文、双语表述、隐私、许可和不确定性，决定退修或合并。合并提案仅收录到仓库，加入应用资料库需要另行审核。

**提交声明**　在 [PR 模板](.github/pull_request_template.md) 中单独写一行 `AI-generated: yes`（AI 生成）、`AI-generated: assisted`（AI 辅助）、`AI-generated: no`（未使用）或 `AI-generated: unknown`（待确认）。另起一行写 `Issue: #编号`，只填实际相关的本仓库 Issue。没有就留空。助手按作者声明标注，缺项会提示补充。

**云端协作**　新 Issue 触发分诊。PR 触发离线校验和完整单测。首次 Fork 可能需先获准运行 CI。非管理员更新 main 需要 PR 和独立 CODEOWNER 审批，作者不能自批。仓库管理员可免 PR 直推，仍需先让同一提交通过 CI。周二香港时间 09:17 计划巡检。查看[维护与通知](docs/maintainer.md)及[实测记录](docs/acceptance.md)。

## 快速启动

在地球上回看两次厄尔尼诺，查证所在地区的观测与官方通告，再把需要持续复查的事项交给个人 Agent。每条资料可回查来源和版本，缺少本地观测时会明确提示。

首次试用请下载完整项目。需要 Python 3.10 或以上，浏览器和命令行客户端共用本地服务。使用 Git 可直接运行以下命令。

```sh
git clone --depth 1 --branch v0.2.2 https://github.com/0xmatchmaker/enso-action-commons.git
cd enso-action-commons
python3 server.py
```

如果已经解压源码，在项目根目录运行最后一行即可。保持终端开启，打开 [中文首页](http://127.0.0.1:8000/app/) 或 [English](http://127.0.0.1:8000/app/en.html)。服务只监听本机。可用 `--port 8080` 更改端口，命令行客户端相应设置 `ENSO_URL=http://127.0.0.1:8080`。

## 试用三条路径

| 想了解什么 | 试一试 |
| --- | --- |
| 两次事件有哪些异同？ | 拖动地球或用方向键旋转。切换 1997–98 与 2026，播放海温变化，进入「历史对照」查看 Niño 3.4 周序列和历史影响。 |
| 本地有什么变化？ | 在「地区资料」选香港，点「刷新公开来源」。回首页输入「关注香港的降雨变化，有新观测时提醒我」。再查武汉，比较缺测时的简报。 |
| 怎样贡献经验？ | 在「亲历经验」中选择「写下经历」，整理草稿，逐项选择公开、翻译和转述权限。请用合成内容试用[本机审核与撤回](CONTRIBUTING.md)。 |

<details>
<summary>查看个人简报和历史对照截图</summary>

![香港降雨个人简报示例，含观测时段、来源和授权复查入口](docs/brief.png)

![1997 年和 2026 年的海温距平对照及历史时间线](docs/compare.png)

</details>

## 安装 enso-watch

**本版网页提供仓库中的 v0.2.2 固定包。** 本机服务发送前会比对 SHA-256。Skill ZIP 只含客户端和说明，使用时仍需运行项目服务。已有源码的用户可以直接在另一个终端试用。

```sh
python3 skills/enso-watch/scripts/enso.py brief --region 香港 --layer rain --lang zh
python3 skills/enso-watch/scripts/enso.py history --region world --lang en
python3 skills/enso-watch/scripts/enso.py lookup --id cpc-diagnosis
```

在 macOS 或 Linux 上，可在仓库根目录用以下命令校验并安装。把 `.local/skills` 换成宿主的技能目录。升级或回退前先暂停关注，再指定目标版本的 ZIP 和对应校验值。仓库保留了 [v0.2.0、v0.2.1 包及校验文件](releases/)。

```sh
python3 skill_release.py --install .local/skills \
  --archive releases/enso-watch-0.2.2.zip \
  --sha256 e60ee2af8d6e75bee471588deb6f068604114b767009e43bb358e66c315b65ed
```

## 数据与授权

- **资料范围**　全球海温距平覆盖 13 个固定日期，12 月 16 日、21 日为初步分析。首页分开标注日图和周中心日。联网可刷新香港观测、香港次日预报、警告及 NOAA 周指数。
- **手动刷新**　在项目根目录运行 `python3 server.py --refresh`。用 `python3 skills/enso-watch/scripts/enso.py lookup --id nino34` 查看观测日、获取时间、有效性。断网保留最近一次有效数据，过期值不进简报。[来源与复现](docs/sources.md)。若 Python 缺少系统证书，可安装 `certifi`。
- **持续关注**　终端定时联网需在 `authorize` 时另加 `--refresh`，见[示例](skills/enso-watch/examples/brief.md)。网页按本机规则整理简报。确认频率、截止时间并授权后才复查。每次保存一个委托，关闭页面后停止，重开时未到期的授权仍有效。命令行调度需保持前台运行。两端都可暂停、恢复或取消。
- **隐私与判断**　个人安排留在本机。示例均为合成内容，投稿审核与撤回限本机。程序不会自动发帖、付款、联系他人或修改行程。简报不能替代当地官方预警。

## Our vision

**Turning global scientific discoveries into humanity's collective capacity to act.**

[Visit the English site](https://0xmatchmaker.github.io/enso-action-commons/en.html) · [Explore the example](https://0xmatchmaker.github.io/enso-action-commons/en.html#path) · [Contribute](#contribute-with-your-agent)

The atmosphere crosses borders. How can a finding revised today reach a community that speaks another language while there is still time to act? Action Commons invites people and their AI agents to work together on shared risks, starting with El Niño.

**Scientists and open research institutions → a global network of agents → shared regional understanding of risk → coordinated action → local experience and observations returned to researchers**

- **Carry scientific voices across borders.** Keep sources, limits and uncertainty visible. Corrections should reach everyone who relied on an earlier version.
- **Share evidence and decide locally.** Keep disagreements visible. Communities, industries and public authorities choose how to coordinate. Distinguish research outlooks from official local warnings.
- **Make participation open to everyone.** Ask your agent to check a source, translate a finding or follow a region. People who lived through an event decide whether and how their experience may be used and when to withdraw it.

The commons includes our capacity to understand shared threats and coordinate a response. The public site explains the mission and ways to join. Today's tools support local exploration and checked drafts. Global automated distribution and coordination are goals.

**2027 offline pilot** · Download the [global outlook](pilots/global-outlook/Global-Outlook.html) or [extreme scenarios](pilots/global-stress/Extreme-2027.html) and open the file in a browser. Review 17 forecasts or test a delivery delay in Chinese, English or Spanish. [Sources, limits and reproducibility](pilots/README.md)

[Planned for v0.3 · Forecast Watch](docs/forecast-watch.md) will track revisions and identify relevant regions, communities and time windows, starting with Judah Cohen’s polar vortex outlooks.

## Contribute with your agent

> Read AGENTS.md at https://github.com/0xmatchmaker/enso-action-commons, pick an open task, check the original source and draft one bilingual contribution. Run the checks and show me the evidence, limitations and changes. Wait for my confirmation before submitting a PR.

Use the full **v0.2.2** source or a current **main** checkout with Python 3.10+. Follow [AGENTS.md](AGENTS.md) or the [contribution Skill](skills/enso-contribute/SKILL.md). Run `python3 contribute.py tasks` to find a gap. Use `python3 contribute.py template pe-fisheries pe-anchovies-1972` as a starting point. Save the completed proposal to `contributions/<id>.json`. Run `python3 contribute.py check`, then `python3 contribute.py preview <id>` and the [tests](CONTRIBUTING.md#测试).

The [chlorophyll example](examples/pacific-chlorophyll-2015-10.json) came from a first-time agent working in a clean clone. The [NASA maps](https://science.nasa.gov/earth/earth-observatory/el-nino-disrupts-the-marine-food-web-86895/) compare all of October 2014 with just the first 20 days of October 2015. That distinction matters when interpreting the difference. No test PR was opened.

Keep personal accounts out of Git. The contributor confirms exactly what can be shared. A human maintainer checks the source, translation, scope, permission and limits before deciding whether to merge. Proposals stay separate from the live catalogue.

In the [PR template](.github/pull_request_template.md), put `AI-generated: yes` (generated), `AI-generated: assisted`, `AI-generated: no` or `AI-generated: unknown` on its own line. On a separate `Issue:` line, use the actual local issue number with a leading `#`. Leave it blank if none applies. The bot reflects the author's declaration and checks issue references. It flags missing information.

New issues trigger triage. PRs run validation and the full test suite. First-time forks may need permission to start CI. Non-admin updates to main require a PR and independent code owner approval. Authors cannot approve their own PRs. Repository admins can push directly after CI passes on the exact commit. The [maintainer](docs/maintainer.md) is scheduled for Tuesdays at 09:17 Hong Kong time. See [verification and limits](docs/acceptance.md).

## English quick start

[Download the full v0.2.2 source](https://github.com/0xmatchmaker/enso-action-commons/archive/refs/tags/v0.2.2.zip), extract it and run `python3 server.py` from the project root with Python 3.10+. Open the [English app](http://127.0.0.1:8000/app/en.html). No cloud account or model key is required.

Select **Regions** and refresh Hong Kong’s public sources. Try “Watch Hong Kong rainfall and tell me when new observations arrive.” Review the sources and gaps before authorizing checks. The browser uses local rules and checks only while open. The Python client needs a running foreground process. Local briefs cannot replace official warnings.

This checkout targets [v0.2.2](docs/v0.2.2.md). The 13 fixed maps include preliminary OISST for 16 and 21 December 2026. Weekly dates are independent. Use `python3 server.py --refresh` for a manual provider check, including the Hong Kong next-day forecast. Check `coverage`, `retrieved` and `freshness` with `python3 skills/enso-watch/scripts/enso.py lookup --id nino34`. Offline data is retained and expired values are excluded from briefs. Add `--refresh` to `authorize` only for approved network checks.

[Download enso-watch v0.2.2](https://github.com/0xmatchmaker/enso-action-commons/releases/download/v0.2.2/enso-watch-0.2.2.zip) and verify its [SHA-256](releases/enso-watch-0.2.2.zip.sha256). The Skill requires the local service. See the [installation guide](skills/enso-watch/README.md), [examples](skills/enso-watch/examples/brief.md) and [API](contracts/README.md).

## 特别致谢

感谢以下七个开源项目的作者、维护者和贡献者。你们公开分享研究方法和产品设计，帮助更多人读懂气候信号、了解当地影响。本项目使用的数据及其出处见[资料来源](docs/sources.md)。

**Special thanks** to the authors, maintainers and contributors of these seven MIT-licensed projects for sharing their research methods and product designs. Their work helps people understand climate signals and local impacts. See [Data sources](docs/sources.md) for the data used in ENSO Action Commons.

| 开源项目 · Project | 公开分享的工作 | Contribution |
| --- | --- | --- |
| [El Niño Dashboard](https://github.com/jp1309/el-nino-dashboard) | 展示热带太平洋每周海温变化，帮助读者对照 Niño 区域指数与 NOAA 的官方预测。 | Weekly Pacific sea temperatures, Niño region indices and NOAA forecasts. |
| [ENSO Ready Global](https://github.com/amberbellou/enso-ready-global) | 将当地历史降雨、季节预测和防范建议整理成通俗的多语言简报。 | Plain-language local briefings with rainfall history, seasonal outlooks and preparedness checklists. |
| [ENSO Analytics](https://github.com/SAI-798/ENSO-Analytics) | 结合气候记录、农作物产量、经济损失和受灾人口数据，分析历史事件的社会影响。 | Historical analysis of crop yields, economic losses and populations affected by climate events. |
| [Climate Observer](https://github.com/Matt29/climate-observer) | 通过交互地球和地图呈现海陆温度距平，并追踪海冰变化与珊瑚白化风险。 | Interactive maps of ocean and land temperature anomalies, sea ice and coral bleaching risk. |
| [El Niño Atlas](https://github.com/AlKhourdajie/El_Nino_Atlas) | 在同一页面对照一次厄尔尼诺事件的预报、提前采取的行动和实际影响，标明证据和记录缺口。 | A single view of forecasts, anticipatory action and observed impacts for one El Niño event, with evidence and gaps clearly marked. |
| [ENSOwatch](https://github.com/Kripankc/el-nino-drought-agent) | 让农户按地点和作物对比当季降雨与作物需水量，并查看每条建议的依据。 | Local comparisons of seasonal rainfall and crop water needs, with the evidence behind each recommendation for farmers. |
| [Barkley El Niño](https://github.com/mmwangONC/barkley-el-nino) | 用图表和定期海况报告对比温哥华岛近海历年观测，追踪厄尔尼诺信号。 | Charts and regular ocean reports that compare conditions off Vancouver Island across years and track El Niño signals. |

## 项目文档

[需求原文](docs/产品需求报告-全球厄尔尼诺灾难经验网络.md) · [18 项 MVP 验收](docs/acceptance.md) · [资料来源](docs/sources.md) · [贡献与测试](CONTRIBUTING.md) · [路线图](ROADMAP.md)

代码使用 [MIT 许可证](LICENSE)。资料、图像与投稿遵守各自来源和授权。
