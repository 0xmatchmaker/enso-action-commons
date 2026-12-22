# enso-watch · v0.2.2

[中文和英文使用示例 / Examples](examples/brief.md) · [Permissions](references/permissions.md) · [Skill](SKILL.md)

从[项目](https://github.com/0xmatchmaker/enso-action-commons)取得同版本完整源码，或在[发布列表](https://github.com/0xmatchmaker/enso-action-commons/releases)核对已发布版本。此 ZIP 只含客户端及说明。用 Python 3.10+ 在项目根目录启动 `python3 server.py`，另开终端，在技能目录执行以下命令。

Start `python3 server.py` in the matching [project source](https://github.com/0xmatchmaker/enso-action-commons) with Python 3.10+. The ZIP contains the client and its documentation. Check the SHA-256 before installation. Run these commands in the skill directory in a second terminal.

```sh
python3 scripts/enso.py brief --region 香港 --lang zh
python3 scripts/enso.py coverage --region Wuhan --lang en
python3 scripts/enso.py situation --region hk --layer rain,land --lang en
python3 scripts/enso.py lookup --id nino34
```

查看周中心日 `coverage`、获取时间 `retrieved` 和有效性 `freshness`。过期周值仍可回查，简报会排除它。项目根目录的 `python3 server.py --refresh` 会联网强制核查。个人关注默认关闭，定时联网还需单独授权 `--refresh`，前台运行时只向终端输出。

Check the week centre, retrieval time and freshness separately. Expired values remain available for lookup and are excluded from briefs. Run `python3 server.py --refresh` at the project root for a one-off provider check. Scheduled network checks require explicit permission and `--refresh` during authorization. The foreground process writes updates to the terminal.
