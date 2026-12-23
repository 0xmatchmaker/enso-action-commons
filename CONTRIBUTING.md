# 贡献、权限与审核

欢迎补充地区官方入口、研究、语言和测试。可用下方任务流程准备 PR。若只提供线索，可在本人确认后通过公开 Issue 提交来源链接、授权、适用地域、时间、缺口和处理步骤。不要在 Issue、PR、截图或 Git 历史中提交真实经历、撤回凭证、联系方式、通知、聊天或行程。Fork 只包含公开数据、代码、规则、模板和合成样例。

## 公开证据提案

按 [AGENTS.md](AGENTS.md) 选择[任务](tasks/tasks.json)。每份提案聚焦一条关系。不同观点可分别提交，写清适用条件与分歧。使用同一原文补充不同时期时须标明区别。任务列表只列尚无示例或提案的缺口，已有草稿不代表问题已解决。

| 证据 | 字段组合 | 写作边界 |
| --- | --- | --- |
| 科学观测或研究 | `scientific` + `supported` | 交代观测对象、指标或研究设计，不把相关当因果。 |
| 历史事件 | `historical` + `supported` | 只写原文支持的时段、地区与影响，不能外推为当下预报。 |
| 待检验推测 | `hypothesis` + `context-only` | 原文只支持背景，两种语言均须说明是假设，写清还需什么证据。 |
| 个人观察 | 本机亲历经验 | 真实经历即使匿名也不进 Git。按下方流程分项授权、审核、撤回。 |

`status` 描述来源与陈述的关系。作者用 `scope` 限定适用对象，用 `uncertainty` 指明证据边界，`source.supports` 说明原文直接支持什么。使用 `public-link-own-summary` 表示只链接公开材料并原创概述，原资料权利归来源方。沿用 [地区编号](data/regions.json) 和 [图层](core-schema/record.json)。时间用年份或年月，区间用斜线连接。

校验器离线检查[提案规范](schemas/contribution.json)、任务范围、日期、引用结构，以及与现有目录、示例和其他提案重复的编号和中英文摘要。它只能提示部分疑似敏感信息。链接可访问性、原文含义、同义重复、授权和隐私需人复核。

## 提交和维护者审核

**确认前停在本机。** 先审阅原文、完整差异、新文件、署名和 Git 提交邮箱。本人确认哪些文件可以长期公开、目标仓库、分支与 PR 文案后再操作。未获得确认时只保留本机草稿。需要安装贡献 Skill 时，把 `skills/enso-contribute/` 复制到宿主的技能目录，仍在项目根目录运行命令。

在 [PR 模板](.github/pull_request_template.md) 独立一行填写 `AI-generated: yes`（AI 生成）、`AI-generated: assisted`（辅助）、`AI-generated: no`（未用）或 `AI-generated: unknown`（待确认）。另起一行填 `Issue: #编号`，只关联确实相关的本仓库 Issue，无对应项就留空。不得填写 PR 编号或为补字段虚构 Issue。首次 Fork 可能需维护者允许启动 CI。非管理员更新 main 需要 PR 和独立 CODEOWNER 审批，作者不能自批。仓库管理员可免 PR 直推，仍需先让同一提交通过 CI。标注依据作者自报，缺失字段不会单独拦截合并。详见[协作流程](docs/maintainer.md)。

In the PR template, use one standalone `AI-generated: yes` (generated), `AI-generated: assisted`, `AI-generated: no` or `AI-generated: unknown` declaration. Use a separate `Issue:` line with a real related local issue number prefixed by `#`. Leave it blank if none applies. Never invent a link or use a PR number. First-time forks may need permission to run CI. Non-admin updates to main require a PR and independent code owner approval. Authors cannot approve their own PRs. Repository admins can push directly after CI passes on the exact commit.

以已获本人确认的个人 Fork 为例，将 `YOUR_LOGIN`、文件名和分支换成实际值。首次参与可在 GitHub 上创建个人 Fork。若本地只有上游 `origin`，用 `git remote add fork https://github.com/YOUR_LOGIN/enso-action-commons.git` 关联个人副本。核对 `fork` 指向该副本，确认暂存区没有其他文件。若准备提交的 diff 与已确认内容不同，停下来重新确认。

```sh
git remote -v
git switch -c add/pe-anchovies-1972
git add -- contributions/pe-anchovies-1972.json
git diff --cached --check
git diff --cached
```

下列命令会提交并公开内容。使用已登录的 GitHub CLI，按 [PR 模板](.github/pull_request_template.md)填写来源、边界与测试结果。也可以在个人 Fork 的网页上选择向上游 `main` 发起 PR。

```sh
git commit -m "补充秘鲁沿岸历史生态资料"
git push -u fork add/pe-anchovies-1972
gh pr create --repo 0xmatchmaker/enso-action-commons --base main --head YOUR_LOGIN:add/pe-anchovies-1972
```

维护者打开原始资料，逐项比对图表日期、范围、单位、两种语言、推断与引用许可，确认无隐私泄露、同义重复或未披露的冲突。复跑 `check` 与单测，无法核实就退回。CI 通过不会自动合并。提案合并后可用 `preview` 回查。若要加入应用，另开经人工审核的目录变更，同步 `data/sources.json`、`data/history.json` 或 `data/atlas.json` 与[发布记录契约](core-schema/record.json)。迁入时应保留出处和边界，避免两处同时保留同一条提案。推测、个人观察不作为已核实研究导入。

## 亲历者与审核人

网页默认只保存浏览器草稿。提交前需要确认准确性与去标识化。页面分别询问匿名、网页、翻译、Agent 转述、再分发和长期公开权限，服务器不收集署名。投稿的自由文本和浏览器草稿均为本地明文，请勿填写真实姓名、敏感医疗细节、未成年人信息或精确地址。撤回凭证仅在提交时返回一次，由该浏览器保存。清除浏览器数据会失去凭证。

单机审核人须可访问运行服务的本地账户。以下命令直接使用同一个数据库，无线上管理接口。将 STORY_ID 换成待审编号。

```sh
python3 server.py --review list
python3 server.py --review approve STORY_ID
python3 server.py --review reject STORY_ID
```

通过或退回二选一。核实原语言、地区适用性、匿名化、译文与授权。不确定时退回，未经核验的经验不得包装成预测、普遍规律或官方命令。作者随时可修改后重新送审、暂停或撤回。未授权长期公开的投稿，审核通过满 30 天后在下一次资料查询时暂停。撤回将正文、译文从本机数据库移除，变更流仅保留编号、区域等状态信息。外部复制件、截图、离线副本和独立备份无法远程回收。

这是可信本机上的试点。浏览器和独立客户端按不同渠道筛选授权，渠道参数不提供身份验证。勿将服务绑定公共网络或做代理对外开放。正式开放前仍需维护者任免、权限隔离、申诉流程、受控缓存清理时限和高风险建议复核机制。

## 测试

每次发布先同步 `commons.py`、技能的 `SKILL.md` 和说明中的版本，再运行 `python3 skill_release.py` 生成新版本的 ZIP 与 SHA-256，保留旧版供回退。打包清单见 `skill_release.py` 的 `SKILL_FILES`。本机网页按版本提供发布包，校验失败时拒绝下载。更新 README 的版本链接和校验值后运行测试。发布前核对[真实验收范围](docs/acceptance.md)，按[受保护的更新流程](docs/maintainer.md)更新 main 后对同一提交复查 CI，再创建标签，核对说明、ZIP 和校验文件。

```sh
python3 contribute.py check
python3 -m unittest discover -s tests -v
```

浏览器测试使用 Chrome 和临时隔离库。第一终端在仓库根目录运行以下命令。

```sh
mkdir -p .review
npm install --prefix .review --ignore-scripts playwright-core@1.56.1
ENSO_DB=.review/qa.db python3 server.py --port 18788
```

第二终端在同一目录运行以下命令。测试向指定库提交、批准并撤回合成内容。

```sh
ENSO_URL=http://127.0.0.1:18788 ENSO_DB=.review/qa.db NODE_PATH="$PWD/.review/node_modules" node tests/browser.cjs
```

修改契约、地区、资料或技能时，请同步双语示例、记录版本和测试。地区分支在目录注明上游版本、变动、维护者、测试日期与兼容状态。社区分支不得自称官方。
