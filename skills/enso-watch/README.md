# enso-watch · v0.2.0

[中文和英文使用示例 / Examples](examples/brief.md) · [Permissions](references/permissions.md) · [Skill](SKILL.md)

在仓库根目录启动 `python3 server.py`。从技能目录执行以下命令，查询香港与武汉的数据覆盖。

Start the local server from the repository root. Run in this directory.

```sh
python3 scripts/enso.py brief --region 香港 --lang zh
python3 scripts/enso.py coverage --region Wuhan --lang en
```

默认不定时、不写入个人信息。完整授权后可通过前台进程复查，通知仅输出到终端。技能不附带资料服务器。
Download the ZIP from the local Agent Skill page. Pin and verify its checksum before installing.
