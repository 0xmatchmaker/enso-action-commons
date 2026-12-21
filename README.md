# ENSO Action Commons

**全球厄尔尼诺个体行动网络** 是一个完全开源的个人 Agent 行动网络首版。

它把公开的 ENSO 观测、区域资料、历史研究和授权经验放在同一套版本化记录中，让个人 Agent 帮助用户理解变化、追踪更新并准备下一步。网页、地图和 GitHub 用于公共资料、贡献和核查。重大行动仍由人类决定。

## 当前版本

仓库现在包含一个可本地运行的 MVP：

- 中文个人 Agent 行动驾驶舱，支持香港、武汉、上海和东京观察点
- 中英文关键界面切换
- 独立英文公共资料入口 `app/en.html`
- 全球、区域、历史与经验、变化、回查五种公共资料查询
- 记录编号、版本、覆盖期、新鲜度和来源链接
- 亲历经验本地草稿流程，默认不上传、不提交
- 权限状态和外部动作边界展示
- 首个 `enso-watch` Skill 规范、公共资料 JSON Schema 和合成测试样例

数据是可审阅的静态快照。当前页面不连接实时预警服务，也不执行购票、付款、改日历、联系他人、公开经验、迁移或撤离等外部动作。

## 本地运行

需要 Python 3。在仓库根目录运行：

```bash
python3 -m http.server 8000
```

打开 <http://localhost:8000/app/>。页面会从 `data/` 读取静态资料。直接双击 HTML 文件会因为浏览器的文件权限限制而无法加载 JSON。

## 目录

```text
app/                       个人 Agent 行动网络演示页
contracts/                 公共资料记录契约
data/                      版本化观测、来源、变化和合成经验样例
docs/                      产品需求报告
skills/enso-watch/         首个 Skill 说明与权限边界
tests/                     无依赖的静态验收脚本
```

## 公共资料约束

每条记录保留稳定 ID、状态、来源、版本、覆盖期和新鲜度。缺测、过期、撤回、冲突和来源失败不能被静默补写。全球 ENSO 指数、历史相似度和单条亲历经验不能单独触发迁移建议。

## 亲历经验与隐私

经验草稿只保存在浏览器本地。公开投稿前需要分别确认准确性、匿名展示、翻译、Agent 读取和再分发授权。真实经验不能写入不可撤回的 Git 历史。已被他人复制的公开内容也不能承诺完全收回。

## 测试

```bash
python3 tests/test_static_site.py
```

## 贡献

请先阅读 [`CONTRIBUTING.md`](CONTRIBUTING.md)、[`skills/enso-watch/SKILL.md`](skills/enso-watch/SKILL.md) 和 [`contracts/public-data.schema.json`](contracts/public-data.schema.json)。代码采用 [MIT License](LICENSE)。外部数据仍受各自许可、引用要求和使用条款约束。
