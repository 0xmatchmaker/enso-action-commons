# ENSO Action Commons v0.3 需求 · 预测快报 Forecast Watch

[主项目](https://github.com/0xmatchmaker/enso-action-commons) · [路线图](../ROADMAP.md) · [产品需求](产品需求报告-全球厄尔尼诺灾难经验网络.md) · [个人 Agent 使用指南](https://github.com/0xmatchmaker/enso-action-commons/blob/main/skills/enso-watch/SKILL.md) · [现有数据契约](https://github.com/0xmatchmaker/enso-action-commons/blob/main/contracts/README.md)

**规划中 · 2026-12-26**　当前发布版为 v0.2.2。下文定义 v0.3 的产品需求和验收样例。尚未接通极涡数据、自动订阅或公网推送。

## 一个用户能提前做什么决定

> 我在武汉，11 月 15 日办户外活动，11 月 8 日下午五点前可以免费改期。世界各地的天气预测有了变化，我需要现在就改期吗？

这是虚构的测试委托，时间按武汉当地计算。用户只需把地点、要做的决定和最后期限交给自己的 `enso-watch`。公共项目负责跟踪专业来源、保留分歧并发布中英快报。个人 Agent 在本机比较最新信息和用户的选择。用户决定是否改期、是否授权复查。私人日程不上传。

| 何时 | 用户应该得到什么 |
| --- | --- |
| 首次公开 | 关注极涡的人可立即看到原始判断、目标时段和分歧。仅关注武汉的家庭在没有本地依据时不会收到寒潮通知。 |
| 预测时间改变 | 已订阅的人看到旧时段、新时段和修改依据。组织者的免费改期截止日保持不变。 |
| 决定之前 | 获得授权后，在用户指定的复查时间查当地预报、官方通告及有效期。资料不足时说清缺口，提示仍来得及确认的备选方案。 |
| 后续更正或解除 | 更新同一事件，向仍订阅的已提醒者说明变化。官方预警按发布机构原文、范围和时效独立转达，不等待其他模型一致。 |

**模拟 11 月 2 日的双语答复**　以下仅演示已授权同时关注极涡和活动期限的用户。假设未取得武汉预报，用户已约定 11 月 7 日复查。

> [科恩本期分析](https://published.aer.com/aoblog/pdfs/AO_PV_Analysis_2026-11-02.pdf#page=2)把北半球平流层极涡明显扰动的预期从 11 月上旬推迟到了中旬。仅凭这个信号无法判断武汉 15 日的天气。我还没取得当地预报。你可以先问场地方能否保留室内备选。我会在 7 日复查当地信息，赶在 8 日 17 点免费改期截止前告诉你结果。

> Cohen now expects the major disturbance of the Northern Hemisphere stratospheric polar vortex in mid-November, later than his previous outlook. This signal alone cannot tell us the weather in Wuhan on November 15. I have no local forecast yet. You can ask the venue to hold an indoor option. I’ll check local information on November 7, before free rescheduling ends at 5 pm local time on November 8.

## 首个回放案例 · 2026 年北半球极涡

[MIT 研究人员 Judah Cohen](https://cee.mit.edu/people_individual/judah-cohen/)担任 AER 季节预测主任。他的[北极涛动与极涡专栏](https://published.aer.com/aoblog/aoblog.html)列出冬季每周更新、春夏时段每两周更新的安排。以下按报告标注日整理，资料查阅于 2026-12-26。仅链接原件并概述，报告日期不代替首次公开时间。

| 证据 | 这时能说什么 | 回放时要保留的边界 |
| --- | --- | --- |
| [10 月 13 日，第 2、5 页](https://published.aer.com/aoblog/pdfs/AO_PV_Analysis_2026-10-13.pdf#page=2) | 科恩预期 11 月初极涡可能拉伸。 | 拉伸不等于分裂，也不表示风向一定反转。 |
| [10 月 26 日，第 2、7 页](https://published.aer.com/aoblog/pdfs/AO_PV_Analysis_2026-10-26.pdf#page=2) | 科恩预期 11 月上旬可能出现异常早的强扰动。他比较了 GFS 和 ECMWF 的不同演变，考虑较弱或重大平流层突然增温两种可能。 | 标注为专家解读，列出所参考的模式。不能当作第三套独立模式，更不能预填事件日期。 |
| [10 月 27 日，FOX Weather 采访](https://www.foxweather.com/extreme-weather/historic-polar-vortex-disruption-earlier-winter) | 至迟在这篇采访发表时，公众已有渠道读到科恩对 11 月极早扰动的判断。 | 采访的发表时间只适用于采访。无法从中推定专栏 PDF 最早何时上线。 |
| [11 月 2 日，第 2、7 页](https://published.aer.com/aoblog/pdfs/AO_PV_Analysis_2026-11-02.pdf#page=2) | 预计时间推迟至 11 月中旬。科恩解释了拉伸与分裂的差异。 | 通知时间修订。继续保留 10 月的原始判断。 |
| [11 月 9 日，第 2、17 页](https://published.aer.com/aoblog/pdfs/AO_PV_Analysis_2026-11-09.pdf#page=2) | 扰动已在进行，科恩预计很可能达到重大平流层突然增温的门槛。 | 这时仍需等待风向反转的分析资料。 |
| [11 月 16 日，第 3 页](https://published.aer.com/aoblog/pdfs/AO_PV_Analysis_2026-11-16.pdf#page=3) | 科恩以北纬 60°、10 hPa 纬向平均风由西转东为判据，将重大平流层突然增温（SSW）记在 11 月 11 日。 | 10 月 26 日至 11 月 11 日相隔 16 天。它衡量报告标注日与所述事件日的间隔，无法据此声称公众提前 16 天收到准确预警。 |
| [11 月 16 日，第 6 页](https://published.aer.com/aoblog/pdfs/AO_PV_Analysis_2026-11-16.pdf#page=6) | 科恩回顾团队的简化极涡强度模型，称其提前 30 天预测到 11 月 15 日前后的减弱峰值。 | 尚未核实这次模型运行在 10 月公开的带时间戳原件。减弱峰值和首次反转是两个检验目标。不得把回顾写入 10 月快报。 |

**分歧要保留。** [Andrej Flis 的分析](https://www.severe-weather.eu/global-weather/polar-vortex-stratospheric-warming-impact-wave-thanksgiving-2026-united-states-canada-europe-fa/)写的是 11 月 10 日。[NOAA CPC 当季分析图](https://www.cpc.ncep.noaa.gov/products/stratosphere/SSW/gif_files/U_10mb_60N_2026-2027.png)可对照风速变化。逐日数值、时间口径与分析产品核清前，分别列明来源，不自行裁定相差一天的原因。[NOAA 的形态说明](https://www.climate.gov/news-features/blogs/polar-vortex/polar-vortex-hitting-brakes)区分位移与分裂。单条风速曲线无法证实极涡分裂，也不能证明某地将有寒潮或给出厄尔尼诺归因。

## 接进现有产品

以下是对[本地接口](../contracts/README.md)的拟议扩展。网页和个人 Agent 读取同一事件、同一版本的公开记录，已有安装升级前继续使用原接口。

| 现有入口 | v0.3 要求 |
| --- | --- |
| `/api/coverage`、`/api/situation` | 分开显示可用的全球信号、本地资料和缺口。允许单独关注极涡。地区匹配需有明确的区域依据，禁止将半球范围直接匹配给所有城市。 |
| `/api/changes`、`/api/lookup` | 同一事件用稳定编号和递增版本，按关注范围取变化。显示上次与本次判断、原因和原件。换地区或主题时重建基线。只在资料允许的范围内回查旧版。 |
| `/api/history` | 可选展示有授权的当地经验，解释哪些决定需要预留时间。亲历者控制原意、翻译授权和撤回。经验不作为预测票数。 |
| `enso-watch` 的授权与复查 | 持续检查须明确范围、频率、截止与停止方式。不能调度时提供一次性结果，明确未设置提醒。更改预约、付款或联系他人须由本人另行决定。 |

**最小公开记录**　事件编号、版本、来源类型（模式输出、专家解读、官方通告或事后分析）、上游模式与运行批次、原始链接与页码、变量及单位、空间范围、预测目标与有效时段、前后变化、未确定项、中英摘要和复查条件。分开保存起报、首次公开、平台发现、快报发布的时间及时区。缺时间留空并注明精度。个人截止时间、提醒设置和送达回执只保存在授权环境。

**来源接入顺序**　先用科恩专栏做人工历史回放。再验证 [NOAA CPC 平流层监测](https://www.cpc.ncep.noaa.gov/products/stratosphere/SSW/)和 [ECMWF 次季节预报](https://www.ecmwf.int/en/forecasts/about-our-forecasts/sub-seasonal-range-forecasts)的数值来源、时效、更新频率和[开放范围](https://www.ecmwf.int/en/forecasts/datasets/open-data)。按变量、地区和提前量链接来源方检验结果，保留分歧，不自设模型排名。公开可读不自动授予抓取或再分发权。新来源接入前核对许可与可存档范围。

## 交付与验收

1. **先验收回放。** 逐份输入当时可见的材料。缺少准确公开时刻的记录只能模拟按报告顺序阅读。10 月输出中不能出现 11 月观测、事后模型说明或本地灾情。11 月 2 日产生一次修订，后续分析另列。冻结预测目标和检验窗口，分别记录命中、误报、漏报、时间偏差与无法判断的情况。
2. **再验收个人决策。** 用同一版本测试极涡订阅者、只关注武汉的家庭和临近截止的活动组织者。三者分别收到信号更新、无本地依据时不打扰、按约定复查并反馈缺口。未授权时零后台任务。模拟来源中断、恢复、更正、减弱和用户取消。失联不算解除，同版不重复，取消后停止通知。
3. **最后试测时效。** 只对获准自动读取、有可核验发布时间的来源试测。目标为至少 95% 的应报更新在首次公开后 60 分钟内生成双语快报。用源站清单独立对账，漏报和失败计入分母。缺首发时间的另报发现至发布耗时。另列投递耗时及无回执数，不能把生成算作送达。
4. **检查实际价值。** 在自愿测试中，本机统计有多少次委托在截止前收到可核实的本地信息、多少次仅能提示缺口、多少次已过期。只分享经授权的汇总，不能用发送量替代提前做决定的机会。

## 可认领的工作

- 查找科恩团队 10 月模型原报和公开时间证据。
- 核对 11 月反转日期的逐日资料。
- 验证数值源许可与修订记录。
- 用不同语言和地区复测截止日前的提醒。

贡献流程见 [AGENTS.md](../AGENTS.md)。不提交私人安排或无授权原件。
