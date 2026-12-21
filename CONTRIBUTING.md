# 贡献指南

感谢参与厄尔尼诺观测站。项目面向公众和研究协作者，优先接受小而可验证的改动。

## 提交前检查

- 说明改动解决的问题，以及覆盖的区域和时间。
- 为每条新数据填写原始来源、来源类型、更新时间、单位和处理步骤。
- 不把相关性写成因果关系。没有原始研究支持时，使用“与……方向一致”或“待验证”。
- 不删除已有来源记录。来源失效时标记状态并补充替代来源。
- 不提交 API 密钥、个人信息、私聊内容或受限制的数据文件。

## 开发流程

1. 从 Issue 或路线图选择一个小任务。
2. 创建分支，例如 `feature/noaa-precipitation`。
3. 修改 `data/`、`app/` 或文档，并在本地运行示例。
4. 提交 Pull Request，说明数据来源和验证方式。

## 数据记录约定

`data/observations.json` 中的记录使用以下字段：

- `id`：稳定的唯一标识
- `dimension`：监测维度
- `region`：区域
- `status`：`observed`、`forecast` 或 `research`
- `summary`：不超过几句的事实摘要
- `interpretation_note`：边界和不确定性说明
- `observed_period`：观测或研究覆盖时段
- `updated_at`：本项目整理或抓取时间
- `source_id`：指向 `data/sources.json`

代码问题、来源建议和数据校订请分别开 Issue，避免把未经核验的数字直接合并到主分支。
