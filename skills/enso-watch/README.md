# enso-watch · v0.2.1

[中文和英文使用示例 / Examples](examples/brief.md) · [Permissions](references/permissions.md) · [Skill](SKILL.md)

先从 [v0.2.1 发布页](https://github.com/0xmatchmaker/enso-action-commons/releases/tag/v0.2.1) 下载项目源码。技能包只含客户端。使用 Python 3.10 或以上，在仓库根目录启动 `python3 server.py`。保持服务运行，另开一个终端，从技能目录执行以下命令。

The ZIP contains the client. Start `python3 server.py` in the [source checkout](https://github.com/0xmatchmaker/enso-action-commons/tree/v0.2.1) with Python 3.10+. Run these commands from the skill directory in a second terminal.

```sh
python3 scripts/enso.py brief --region 香港 --lang zh
python3 scripts/enso.py coverage --region Wuhan --lang en
python3 scripts/enso.py situation --region hk --layer rain,land --lang en
```

默认不定时、不写入个人信息。完整授权后可通过前台进程复查，通知仅输出到终端。技能不附带资料服务器。
The local Agent Skill page and the GitHub release provide the same ZIP. Verify its SHA-256 before installing. Checks require a foreground process and explicit permission.
