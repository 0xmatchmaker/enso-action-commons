# ENSO Action Commons v0.2.2 验收记录

2026-12-23 香港时间 · [真实修复 Issue #1](https://github.com/0xmatchmaker/enso-action-commons/issues/1) · [验收 PR #2](https://github.com/0xmatchmaker/enso-action-commons/pull/2) · [变更说明](v0.2.2.md)

## 数据与客户端

- **复现与修复**　在 [c71e254](https://github.com/0xmatchmaker/enso-action-commons/commit/c71e254c60aace5d6622efa1fdbbd2c816a37022) 的隔离库放入失效的 12 月 9 日周值。升级并读取与快照一致的真实周表后，健康状态成功，记录仍停在 9 日。修复后离线升级和联网重查均能恢复到 16 日。[回归用例](../tests/test_refresh.py)覆盖同周修订、更新周、异常、失效边界、断网保留以及香港预报当天在首项、次日在首项、缺项和重复。
- **资料复核**　[NOAA 周表](https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for)与 155 条周中心日、距平和海温逐条相符。用对应原始 NetCDF 重新编码的 13 个网格与仓库二进制内容逐字节相同。保留历史日期，新增 12 月 21 日初步分析。[来源与复现](sources.md)
- **真实联网**　运行 `python3 server.py --refresh`，NOAA 和香港观测、预报、警告四项成功。香港 23 日核查选中 24 日。分别从隔离服务下载 0.2.1 和 0.2.2 客户端，验证哈希，授权 `--refresh` 后各跑两轮前台定时检查。四源均成功，每次实验只输出一批变更，游标与服务一致。两轮间隔一秒，第二轮在一分钟合并窗口内。未验证连续跨周运行。

## 协作 Agent 真实事件

使用同仓库的真实修复验收事件。初次分诊、标注及异常提醒由 [c71e254](https://github.com/0xmatchmaker/enso-action-commons/tree/c71e254c60aace5d6622efa1fdbbd2c816a37022/.github/workflows) 运行。部署 [65f121d](https://github.com/0xmatchmaker/enso-action-commons/commit/65f121d611d50de4f13c10d9979e28d54cc1fb52) 后复测了待审提醒。没有代批或调用 PR 合并接口。

| 核验 | 证据与范围 |
| --- | --- |
| Issue 和 PR | [#1](https://github.com/0xmatchmaker/enso-action-commons/issues/1) 触发[分诊](https://github.com/0xmatchmaker/enso-action-commons/actions/runs/51194797979)。[#2](https://github.com/0xmatchmaker/enso-action-commons/pull/2) 触发[自动标注](https://github.com/0xmatchmaker/enso-action-commons/actions/runs/51194888324)，按作者声明显示由 AI 生成及真实关联 #1。[重复处理](https://github.com/0xmatchmaker/enso-action-commons/actions/runs/51195093986)后仍只有一段标注。 |
| 异常通知 | 受控[取消本 PR 的首次 CI](https://github.com/0xmatchmaker/enso-action-commons/actions/runs/51194880923/attempts/1)，[异常作业](https://github.com/0xmatchmaker/enso-action-commons/actions/runs/51194904538)发出[机器人提醒 #3](https://github.com/0xmatchmaker/enso-action-commons/issues/3)，指向同一运行。已在授权账号的 GitHub 通知列表核到该 Issue 的 mention。只确认 GitHub 收件箱，不据此推断本人已读、邮件或手机送达。 |
| 合规与测试 | [同一提交重跑](https://github.com/0xmatchmaker/enso-action-commons/actions/runs/51194880923/attempts/2)通过提案校验和 51 项测试，[完成后巡检](https://github.com/0xmatchmaker/enso-action-commons/actions/runs/51195093868)成功。增加流程用例后[再次通过 54 项](https://github.com/0xmatchmaker/enso-action-commons/actions/runs/51196274717)。本 PR 涉及代码与文档，未新增知识提案。 |
| 原审批保护 | 重跑全绿后 PR #2 无冲突，仍为 `REVIEW_REQUIRED`、`BLOCKED`，批准数为零。原规则没有豁免。2026-12-23 11:53 香港时间，创始账户普通直推 2a4d7cf 被 GH013 拦截。[规则评估 6034076519](https://api.github.com/repos/0xmatchmaker/enso-action-commons/rulesets/rule-suites/6034076519)显示仅 PR 审批未通过。 |
| 管理员直推 | 按维护者决定拆分规则。所有人受[严格 CI、禁止强推和删除](https://github.com/0xmatchmaker/enso-action-commons/rules/30220516)约束。仅当前及未来仓库管理员豁免[PR 审核规则](https://github.com/0xmatchmaker/enso-action-commons/rules/30288447)。[规则评估 6034188504](https://api.github.com/repos/0xmatchmaker/enso-action-commons/rulesets/rule-suites/6034188504)记录了管理员对 65f121d 的普通快进推送，只有 PR 要求豁免，[main CI 通过](https://github.com/0xmatchmaker/enso-action-commons/actions/runs/51242942718)。规则评估接口可能要求管理员登录。 |
| 待审通知 | 作者也是唯一 CODEOWNER，未产生原生自审请求。部署后对[真实 PR 检查重跑](https://github.com/0xmatchmaker/enso-action-commons/actions/runs/51197976909/attempts/2)，[标注作业](https://github.com/0xmatchmaker/enso-action-commons/actions/runs/51243010259)发出[待审留言](https://github.com/0xmatchmaker/enso-action-commons/pull/2#issuecomment-7978695023)。在授权账号的 GitHub 收件箱核到该 PR 的 mention。该留言不代表人工批准。 |
| 权限与 Fork | 线上日志核对 CI 代码只读、分诊只读、标注仅写 PR、异常仅写 Issue。受信作业从 main 检出，不取 PR 产物。首次贡献者运行需批准。无外部 Fork PR 样本，来源与提交匹配只做了[离线检查](../tests/test_collaboration.py)。 |
| 合成自检与巡检 | [标注自检](https://github.com/0xmatchmaker/enso-action-commons/actions/runs/51243187593)与[提醒自检](https://github.com/0xmatchmaker/enso-action-commons/actions/runs/51243195128)都仅用代码读取权限，写入作业均跳过。[手动规则巡检](https://github.com/0xmatchmaker/enso-action-commons/actions/runs/51243199783)成功。周二 09:17 香港时间的定时事件尚无运行样本。 |

### 版本与验证边界

管理员从通过检查的提交直接更新 main。GitHub 可能在发现 PR 的提交已进入 main 后自动将其标为已合并。该状态不代表有人批准了 PR。没有使用其他账号模拟非管理员、外部 Fork 或独立审批。通知验证到 GitHub 收件箱为止，未验证个人已读、邮件或手机推送。参见[当前维护流程](maintainer.md)。

### Verification summary

Real issue triage, attribution, issue linking and CI ran on this repository. Both the cancellation alert and owner review reminder reached the GitHub inbox. Native self-review was unavailable. A direct push was rejected before the policy change. Under the new policy an admin fast-forward succeeded with only the PR rule exempted. CI, deletion and force-push restrictions still apply to everyone. A live external fork, independent reviewer, personal read receipts and the scheduled GitHub run remain unverified. Local foreground checks reached all four providers.

## 本机产品验收

对照[产品需求报告](产品需求报告-全球厄尔尼诺灾难经验网络.md)第 12、13 节。验证范围为本机服务、Chrome 网页和独立 Python 客户端。下表区分本机可用能力和仍需外部验证的部分。

| # | MVP 要求 | 当前交付和核验方式 |
| --- | --- | --- |
| 1 | 中英文网页 | 在 /app/ 与 /app/en.html 切换语言。浏览器实测桌面和手机宽度。源码公开，服务仅本机可访问。 |
| 2 | Skill 下载、Fork、固定版本与回退 | [版本包](../releases/)和 SHA-256 可下载。测试从 HTTP 下载解压运行，逐文件对比源码与包内内容，验证校验失败拒绝下载，并用 0.2.0、0.2.1 与 0.2.2 实际安装包演练升级与回退。 |
| 3 | 技能目录、权限与兼容性 | [enso-watch](../skills/enso-watch/)及网页安装页提供七项权限、来源、兼容范围和限制。 |
| 4 | 全球地球 | 旋转、缩放、定位、时间轴及图层切换。两段事件共 13 张全球海温距平网格。其他图层按事件显示有出处的地区记录。 |
| 5 | ENSO 状态与来源 | CPC 月度诊断、机构展望和周指数分别呈现。月度诊断与地图为固定版本。地区页可刷新周指数。见[来源](sources.md)。 |
| 6 | 1997–98 入口 | 首页切换历史事件，点击时间点或播放。 |
| 7 | 时间线与影响 | 历史页对照两年周序列，列出信号、后果和回顾性行动窗口。历史不能预测当前地区风险。 |
| 8 | 地区查询 | 香港为联网试点，武汉保留观测缺口。测试覆盖别名、未收录地区和降水与气温组合筛选。 |
| 9 | 五项公共能力 | [接口与字段](../contracts/README.md)覆盖范围、态势、历史与经验、版本变化、记录回查。测试校验游标范围、前后差异、失联与恢复。 |
| 10 | 草稿、授权和撤回 | 首页识别整理经验的请求，按已有信息填表。测试本地草稿、待审隐藏、审批、分渠道权限、限期公开和撤回。仅单机审核。 |
| 11 | 经验地图与列表 | 按地区中心标记，点选筛选。卡片分享前再次核对版本与授权。 |
| 12 | 英文翻译入口 | 可选译文，需单项授权和审核。合成示例标识机器翻译，作者译文独立标识。见[术语表](../translations/)。 |
| 13 | 行动选项 | [七级框架](../scenarios/)显示条件及缺口。没有已审核的高等级触发规则，不发迁移指令。 |
| 14 | 来源、时间、版本、缺测与权限 | 点击记录编号回查。简报排除过期记录。模拟重复警告、部分缺报与明确撤销，核对版本、来源状态和失效处理。 |
| 15 | 开源与治理 | [贡献指南](../CONTRIBUTING.md)、[经验字段](../experiences/)、[记录结构](../core-schema/record.json)、示例和测试均随仓库提供。 |
| 16 | 至少三个示例 | [三个合成案例](../data/examples.json)覆盖香港、武汉和印度尼西亚，均排除在个人简报之外。另有[历史记录](../data/history.json)。 |
| 17 | 支持授权调度的宿主 | 从下载包运行 Python 前台调度器。实测未授权拒绝、两轮检查仅一次变更输出、暂停、恢复、到期与取消。网页需保持打开。 |
| 18 | 独立客户端复用 | Python 下载包与网页使用同一接口。测试对同一记录比对网页渠道和 Python 客户端的版本。 |

## 复验与局限

[复验命令](../CONTRIBUTING.md)使用隔离库。此次运行 [55 项 Python 测试](../tests/)和 [Chrome 流程](../tests/browser.cjs)均通过。网页测试还核对技能页版本、校验值和下载地址，检查私人事项未进入请求、仅网页授权的经验不会进入 Agent 简报、撤回后译文不可见。四项联网来源另行手动刷新，自动测试不依赖外网。

- 网页以本机规则提取地区、指标和有标签的经验字段，用户确认时间与授权。不能保证理解任意自然语言、复杂日程或判断真实出行影响。无后台推送。Python 宿主在终端输出，第三方 Agent 和云端调度尚未验证。
- 尚未由真实亲历者完成三分钟起草测试，也未由独立维护者验证跨版本长期运行。社区地区分支暂无实际登记，维护者任免、申诉及兼容性目录仍待运营验证。
- 当前撤回覆盖本机服务。多用户身份隔离、跨设备撤回、外部缓存、真实投稿运营和高风险人工复核见[路线图](../ROADMAP.md)。公开试点前仍需确认需求第 15 节的试点地区、授权与治理安排。
