# ENSO Action Commons

全球厄尔尼诺个体行动网络 · v0.2.0

让个人 Agent 根据公开资料比较变化，把原始出处、适用范围和未知项交给你。网页提供地球视图、地区核查和亲历者投稿。所有重大决定由人作出。

[下载 enso-watch / Download Skill](https://github.com/0xmatchmaker/enso-action-commons/raw/refs/heads/main/releases/enso-watch-0.2.0.zip) · [SHA-256](releases/enso-watch-0.2.0.zip.sha256) · [需求原文](docs/产品需求报告-全球厄尔尼诺灾难经验网络.md) · [验收记录](docs/acceptance.md)

![地球与个人委托入口](docs/preview.png)

## 本地试用

需要 Python 3.10 或以上。在仓库根目录运行以下命令。

```sh
python3 server.py
```

打开 [中文首页](http://127.0.0.1:8000/app/) 或 [English](http://127.0.0.1:8000/app/en.html)。程序只绑定回环地址。使用完整服务才能访问资料接口、投稿和下载。可用 `--port 8080` 改端口，并相应设置客户端的 `ENSO_URL`。

1. 在地球上切换 1997–98 与 2026，拖动旋转或用方向键，点击圆点查看地区来源。
2. 在地区资料中点「刷新公开来源」可联网核查香港天文台观测、预报、警告和 NOAA 周指数。无网络时仍可使用仓库快照。若 Python 缺少系统证书，可在该环境安装 certifi。
3. 试问「关注香港降雨，周五接孩子前提醒我」。确认地区、指标和截止时间后才开启复查。再试武汉，观察本地资料不足时的表现。
4. 「我的 Agent」能暂停、恢复、取消。网页每次只保存一个委托，关闭页面后停止，重新打开时未到期的授权仍有效。通知仅在页面内出现。
5. 从首页输入「我在武汉经历过一次洪水，帮我整理成经验」或进入亲历经验页。可以用「信号：…；行动：…」分段填写。逐项授权后再提交。本站是单机试点，审核人通过本机命令审核。请用合成内容试用。详见[治理说明](CONTRIBUTING.md)。

### For personal Agents

Run `python3 server.py` from the checkout. Open the [English app](http://127.0.0.1:8000/app/en.html). Select **Agent Skill** for a ZIP, permissions and compatibility. The browser uses local rules. A model-capable host may invoke the Python Skill to interpret additional context. No model key or cloud account is required.

```sh
python3 skills/enso-watch/scripts/enso.py brief --region "Hong Kong" --lang en
python3 skills/enso-watch/scripts/enso.py history --region world --lang zh
python3 skills/enso-watch/scripts/enso.py lookup --id cpc-diagnosis
```

To pin, upgrade or roll back, supply the desired verified archive, its trusted checksum and a user-selected skill directory. On a POSIX host this switches one symlink. A previous unmanaged installation is left intact. Pause your watch first.

```sh
python3 skill_release.py --install .local/skills --archive releases/enso-watch-0.2.0.zip --sha256 2a7fd0fcea1278b6d67450a9bb59995bacfabe85dc3e9879ae4775dc8e0535eb
```

[Skill 使用示例 / Watch examples](skills/enso-watch/examples/brief.md) · [API](contracts/README.md) · [Data and credits](docs/sources.md) · [Roadmap](ROADMAP.md)

## 边界

地球使用 12 个观测日的固定网格，地区资料覆盖不均。高等级行动只提供判断条件，个人简报不替代官方预警。程序不会自动对外发帖、联络他人、付款、订票、修改安排或撤离。没有遥测。代码采用 [MIT](LICENSE)。资料、图像和投稿遵守各自来源与授权。
