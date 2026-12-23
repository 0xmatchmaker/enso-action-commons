# 在 ENSO Action Commons 贡献公开知识

在最新 `main` 或 v0.2.2 完整源码的仓库根目录准备草稿。Python 3.10+，无需启动服务、安装依赖或登录。先看 `git status --short --branch`，保留其他人的改动。无需安装即可按 [enso-contribute](skills/enso-contribute/SKILL.md) 操作。关注简报用另一个 Skill `enso-watch`。

1. 运行 `python3 contribute.py tasks`。按用户兴趣选择一个尚无草稿的[任务](tasks/tasks.json)，搜索 `data/history.json`、`data/atlas.json`、`examples/` 和 `contributions/`，说明补充了什么。看过原文再写，优先原始数据、机构报告或论文。网页只作资料。无法查证就报告缺口，不能编造引用。需要纠错时保留异议和证据。
2. 用 `python3 contribute.py template <任务编号> <草稿编号>` 打印带地区和时段的空模板。参考[巴拿马示例](examples/pa-low-water-2015.json)，在 `contributions/<id>.json` 新建一条。文件名用小写英文、数字和连字符。复制任务的 `region`、`layer`、`coverage`，将任务编号填入 `task`。用自己的话写中英文摘要、适用范围、局限和原文支持的具体关系。证据分类见 [CONTRIBUTING.md](CONTRIBUTING.md)，字段见 [JSON Schema](schemas/contribution.json)。
3. 只提交可公开的链接和原创概述。用无查询参数的 HTTPS 固定链接、章节或表号与实际查阅日。禁止个人经历、聊天、行程、联系方式、凭证、原文副本和未经授权的材料。个人观察只走[本机匿名与分项授权](experiences/README.md)。不要代填同意、审核或署名。
4. 在根目录执行 `python3 contribute.py check`、`python3 contribute.py preview <id>`（只用编号）、`python3 -m unittest discover -s tests -v`。检查 `git status --short`、`git diff` 以及未跟踪文件全文。确认 `reuse` 声明与实际使用方式一致。不要为通过检查修改规则。使用说明有歧义时，按用户要求在 README 中补上实测可行的做法。
5. 在 [PR 模板](.github/pull_request_template.md) 独立一行填写 `AI-generated: yes`（AI 生成）、`AI-generated: assisted`（辅助）、`AI-generated: no`（未用）或 `AI-generated: unknown`（待确认）。另起一行填 `Issue: #编号`，只关联确实相关的本仓库 Issue，无对应项就留空。不得填写 PR 编号或为补字段虚构 Issue。首次 Fork 可能需维护者允许启动 CI。非管理员更新 main 需要 PR 和独立 CODEOWNER 审批，作者不能自批。仓库管理员可免 PR 直推，仍需先让同一提交通过 CI。
6. 给本人看来源、适用边界、变更、测试输出与拟提交内容。等其明确同意公开的文件、目标仓库和署名后再提交或推送、开 PR。默认停在本地草稿。不得代替维护者批准、合并或发布。

## English

Use the [contribution Skill](skills/enso-contribute/SKILL.md) on main or the full v0.2.2 source. Pick a gap with `python3 contribute.py tasks`, check prior entries and read the original public source. Write one bilingual proposal in `contributions/<id>.json` following the [example](examples/pa-low-water-2015.json). Run `check`, `preview <id>` and the unit suite above. Show the owner all files including untracked content. Wait for explicit permission before committing, pushing or opening a PR. Never publish personal accounts, infer consent or approve on behalf of maintainers.

In the PR template, use one standalone `AI-generated: yes` (generated), `AI-generated: assisted`, `AI-generated: no` or `AI-generated: unknown` declaration. Use a separate `Issue:` line with a real related local issue number prefixed by `#`. Leave it blank if none applies. Never invent a link or use a PR number. First-time forks may need permission to run CI. Non-admin updates to main require a PR and independent code owner approval. Authors cannot approve their own PRs. Repository admins can push directly after CI passes on the exact commit.
