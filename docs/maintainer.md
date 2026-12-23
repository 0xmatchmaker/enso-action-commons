# 云端维护助手 · Commons maintainer

打开 [Actions → Commons maintainer](https://github.com/0xmatchmaker/enso-action-commons/actions/workflows/maintainer.yml)，点一次运行的 **Summary**。按编号回到对应的 Issue、PR 或校验日志。摘要公开可见，只列编号、预设建议和仓库任务编号。分诊报告只读。两个独立工作流负责标注和异常提醒。助手没有仓库内容写权限，不批准、合并、关闭、删除或发布。

[v0.2.2 实测记录](acceptance.md)记录真实 GitHub 事件、合成自检和验证范围。部署取决于默认分支上的受信版本。

## 贡献、审核与通知

1. **发起贡献**　在 [PR 模板](../.github/pull_request_template.md) 填两行，例如下方声明 AI 辅助和一个示意编号。没有关联时留空。GitHub Actions 在新建、重开、推送新提交、编辑 PR 或草稿转待审时运行 [Public contributions](../.github/workflows/contributions.yml)，执行 `contribute.py check` 和完整单测。仅有读权限，不保存 Git 凭证。首次 Fork 可能需要维护者允许跑 CI，合并冲突也会阻止 CI 启动。

   ```text
   AI-generated: assisted
   Issue: #24
   ```

2. **查看自动标注**　[Commons PR metadata](../.github/workflows/collaboration.yml) 在贡献工作流请求和完成时处理目标为 main 的开放 PR。按 `AI-generated: yes`、`AI-generated: assisted`、`AI-generated: no` 或 `AI-generated: unknown` 标出作者声明，缺少或冲突则待确认。只核验明确列出的前 5 个本仓库 Issue 编号，接受独立的 `Issue:`、`Refs`、`Fixes`、`Closes` 行，排除 PR 及失效链接。助手只补普通编号，不加自动关闭指令。编辑原始字段即可，避免修改助手标记区。写入前重读原文与提交，遇到变化跳过，不能保证重读与写入之间的并发编辑原子性。取不到唯一的当前分支与提交就不写。
3. **处理待审**　[CODEOWNERS](../.github/CODEOWNERS) 为全仓库指定 `@0xmatchmaker`。其他作者的非草稿 PR 和草稿转待审由 GitHub 请求代码所有者审核。作者本人不能收到给自己的审核请求。从 v0.2.2 开始，当所有者从本仓库提交非草稿 PR，贡献检查成功且提交仍匹配，标注作业会在该 PR 留言提醒所有者安排独立审核，按提交在最后一页机器人评论中去重。[实测留言](https://github.com/0xmatchmaker/enso-action-commons/pull/2#issuecomment-7978695023)已进入 GitHub 通知收件箱。留言不构成原生审核请求或批准。用 [待我审核](https://github.com/pulls/review-requested) 和 [GitHub 通知](https://github.com/notifications) 查看。新 Issue 和 PR 还可通过 Watch 订阅。邮件及手机推送受个人[通知设置](https://github.com/settings/notifications)控制。
4. **核对异常**　[Commons alerts](../.github/workflows/alerts.yml) 监听贡献校验、巡检、标注的失败、超时等异常以及贡献 CI 的取消。真实异常在仓库内由 GitHub Actions 机器人创建或复用一条公开提醒 Issue，提及仓库所有者，只附运行编号与链接，不抄录日志或投稿。按运行编号检查首条消息和最后一页评论去重。手动演练不发公开通知，提醒流程自身不递归触发。检查即时送达仍需考虑 GitHub 排队和个人通知设置。
5. **检查更新权限**　GitHub 按执行更新的身份应用下列两条规则。原生自动合并关闭。管理员豁免不会产生审核记录，作者仍不能批准自己的 PR。定时巡检会核对生效规则。管理员另在 [Rulesets](https://github.com/0xmatchmaker/enso-action-commons/settings/rules) 复查角色和豁免名单。

## 管理员直接更新 main

| 生效规则 | 范围 | 要求 |
| --- | --- | --- |
| [30220516](https://github.com/0xmatchmaker/enso-action-commons/rules/30220516) · [配置](../.github/main-integrity.ruleset.json) | 所有人，无豁免 | 最新基线上的 GitHub Actions `check` 成功，禁止强推和删除 main。 |
| [30288447](https://github.com/0xmatchmaker/enso-action-commons/rules/30288447) · [配置](../.github/main-review.ruleset.json) | 仅仓库 `admin` 角色长期豁免，包含以后新增的管理员 | 其他更新必须经 PR 和独立 CODEOWNER 审批。新提交撤销旧批准，最后推送者不能提供所需批准。 |

管理员可在本仓库使用 `admin-check/<主题>` 分支先跑[同一套 CI](../.github/workflows/contributions.yml)。分支名不授予权限。确认公开内容和目标仓库后，按以下顺序操作。

1. 从最新 main 准备提交，运行贡献校验和单测，检查差异。向 `admin-check/<主题>` 推送，记下完整提交 SHA。
2. 确认该 SHA 的 GitHub Actions `check` 成功。再次获取 main，确认它是待推送提交的祖先。出现分叉或新改动时重新集成并重跑检查。
3. 用 `git push origin <完整提交SHA>:refs/heads/main` 普通快进推送。核对 main 和通过检查的 SHA 一致，并查看推送后的 CI。勿强推。直接推送不触发 PR 标注、审核请求或 PR 提醒。

## 什么时候查看

| 触发条件 | 检查内容 |
| --- | --- |
| Issue 新建、重开、修改 | 立即提示疑似敏感信息、故障、文档、数据线索缺项或待分诊项。同一 Issue 的新运行取消仍在进行的旧运行。 |
| [Public contributions](../.github/workflows/contributions.yml) 完成 | PR 校验结束后关联当前提交，检查说明、作者自检和提案结构。主分支推送的校验未通过时给出日志链接。成功推送无需额外巡检。 |
| 周二 01:17 UTC，香港时间 09:17 | 巡检开放事项、至少 14 天未更新的事项，以及近期未通过的贡献校验。只匹配过去 7 天更新且任务归属不明的 Issue。资料表单完整时用标题和覆盖范围匹配。 |
| 手动运行 | 选择 **Run workflow** → **main**。默认 `scan` 也考虑更早的待分诊项，`rules` 只查规则，`self-test` 只用两个中英文相关样本和一个无关样本验证模型。自检不会创建 Issue、PR 或评论。 |

有写权限的维护者也可运行 `gh workflow run maintainer.yml --ref main -f mode=scan`。查看已有运行可用 `gh run list --workflow maintainer.yml`。重跑旧事件会沿用原事件上下文，查看最新状态用 `scan`。等待首次贡献者 CI 批准或出现合并冲突时，可能没有新的 CI 完成事件，可手动巡检。

## 如何理解报告

- **证据**　现有 CI 负责全量离线校验和单测。维护助手从默认分支读取 [贡献校验器](../contribute.py) 的 `check_record`，对 PR 中新增或修改的 `examples/` 和 `contributions/` JSON 核对任务范围、引用字段、来源链接格式、双语摘要、证据类型及不确定性。单个 PR 最多检查 50 个文件中的 3 个 JSON，每份至多 32 KiB。超限、重命名、更改规则以及无法取得文件时提示人工检查。单条结构通过不证明原文、授权、账号身份或完整目录去重正确。仍须按 [贡献指南](../CONTRIBUTING.md) 独立核对。
- **范围**　一次巡检最多看最近更新的 50 个开放事项（含最多 4 个详细 PR 检查），另看最久未更新的 10 个。最近 20 次完成的贡献校验按来源仓库、事件和分支取最新结果。旧提交的绿灯不转移给新提交。Fork 的 CI 若未附 PR 编号，在最近 50 个开放 PR 中匹配目标仓库、main、来源仓库 ID、来源分支和提交。匹配不唯一时停止自动关联。
- **模型**　用多语种 [MiniLM-L12-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) 将短文本与[任务](../tasks/tasks.json)的中英文问题比较。它只从现有编号中推荐相近任务。最高余弦相似度低于 0.55 或领先不足 0.05 时交人判断。阈值是分诊经验值，相似度无法证明事实、重复或因果。含疑似联系方式、凭证或超过 4096 字符的文本直接交人复核。
- **限额**　每次最多 1 批。待匹配输入压缩空白、截取前 512 个字符并忽略大小写去重，最多 8 条，对照前 32 个任务，每句最多 128 个 token。定时运行的重试跳过模型，手动运行可主动复测。定时窗口依据 `updated_at`，评论等新活动可能让旧事项再次入选。无持久化历史，超限事项仍在规则报告里。
- **状态**　“仅规则”表示没有推理。“CPU 实际推理”只在推理和结果校验成功后显示。下载、完整性或推理失败时看“模型降级”，保留规则报告，`self-test` 会标为失败。GitHub 数据不完整时作业标为失败，不能把残缺报告当作健康结论。

## 费用、权限与停用

[GitHub Models 已于 2026 年 7 月 30 日停服](https://docs.github.com/en/github-models)。这里直接使用发布者的 [Apache-2.0 量化 ONNX 权重](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2/tree/e8f8c211226b894fcb81acc59f3b34ba3efd5f42/onnx)（约 118 MB）及分词器（约 9 MB）。推理直接在 CPU 上完成，没有推理 API、密钥、按量费用或付费回退。[GitHub 的公开仓库标准运行器免费](https://docs.github.com/en/billing/concepts/product-billing/github-actions)。工作流仅在指定公开仓库的 `main` 使用标准 `ubuntu-24.04`，不上传制品、不保存缓存。转私有前先停用并复核原有 CI 费用。

任务最多 6 分钟，模型步骤最多 4 分钟。GitHub 数据请求至多 32 次，单次连接超时上限 8 秒，65 秒后不再发起新请求。只读报告只给 `contents`、`issues`、`pull-requests`、`actions` 读权限。维护工作流只检出默认分支事件提交，无持久 Git 凭证，不执行 PR 代码、下载 PR 构建物、访问投稿者链接或把正文拼进命令。标注作业单独获得 `pull-requests: write`，提醒作业单独获得 `issues: write`。两者都只运行默认分支受信代码，不读取 CI 产物。v0.2.2 将两者的手动合成自检拆为单独作业，只给 `contents: read`，不传入 API 令牌。检出步骤不保留凭证，模型进程不接收 GitHub API 令牌。模型步骤从 PyPI 和 Hugging Face 按固定版本和 SHA-256 下载文件，文本只在当次运行器处理，临时输入不上传。更新模型或 Python 版本时同步更换校验值，并重跑自检。

- **调整频率**　修改[工作流](../.github/workflows/maintainer.yml)的 `cron`，按 UTC 设置。改变周期时一并调整 [triage.py](../maintenance/triage.py) 的 7 天窗口。GitHub [定时任务可能延迟或跳过，公开仓库 60 天无活动会自动停用定时任务](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)。
- **关闭模型**　在 Settings → Secrets and variables → Actions → Variables 设置仓库变量 `COMMONS_MODEL_OFF=1`，改为 `0` 恢复。关闭期间自检也不会下载模型。
- **暂停写入**　设置仓库变量 `COMMONS_WRITES_OFF=1`，暂停 PR 标注、作者提醒及公开异常提醒。改为 `0` 恢复。CODEOWNERS 审核请求和合并保护独立生效。
- **停用巡检**　在 Actions → Commons maintainer → ··· → Disable workflow，或执行 `gh workflow disable maintainer.yml`。用 Enable workflow 或 `gh workflow enable maintainer.yml` 恢复。原来的 Public contributions 独立运行。

本机回归无需模型依赖。运行 `python3 contribute.py check` 和 `python3 -m unittest discover -s tests -v`。测试用合成事件和固定数据验证边界，不会访问 GitHub。

## Review and notifications

Use standalone `AI-generated: yes`, `AI-generated: assisted`, `AI-generated: no` or `AI-generated: unknown` and an `Issue:` line with verified local issue numbers when applicable. A missing declaration stays unconfirmed. The bot does not infer authorship. CI checks proposals and runs the test suite with read-only access. Only trusted main code handles metadata and alerts. Manual self-tests run in separate read-only jobs.

GitHub requests code owner review for eligible PRs. Authors cannot approve their own work. For a successful non-draft owner PR from this repository, the bot comments to prompt review. Delivery to the GitHub inbox was verified on PR #2. Check the [review queue](https://github.com/pulls/review-requested), [notifications](https://github.com/notifications), [integrity rule](https://github.com/0xmatchmaker/enso-action-commons/rules/30220516), [review rule](https://github.com/0xmatchmaker/enso-action-commons/rules/30288447) and [acceptance evidence](acceptance.md). A bot issue, an inbox entry and personal receipt are distinct observations.

Only the repository admin role, including future admins, is exempt from the PR rule. This exception applies to the actor updating main. Everyone must pass the required GitHub Actions check. Force pushes and deletions remain blocked. To update directly, stage the commit on an `admin-check/**` branch, wait for CI on that SHA, then fast-forward main to that exact commit and verify the main run. A direct push does not generate a PR review request.
