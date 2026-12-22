# 资料来源与复现

网页与 Skill 使用同一服务。基础目录记录在 [sources.json](../data/sources.json)。基础快照采集于 2026-12-21。周表与新增日图于 2026-12-23 香港时间核查。公开客户端按地区和记录版本查证。外部资料不随项目代码重新许可。

| 资料 | 使用方式 |
| --- | --- |
| [NOAA CPC 2026 年 12 月诊断](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_disc_dec2026/ensodisc.shtml) | 11 月观测与一季度展望分别呈现。固定版本不随首页刷新变成新诊断。 |
| [NOAA CPC 周指数](https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for) | 1991–2020 基准。每行提取 Niño 3.4 的周距平与周海温。周值与日图的统计口径不同。 |
| [NOAA NCEI OISST v2.1](https://doi.org/10.25921/RE9P-PT57) | 各日文件的 anom，基于文件说明中的 1971–2000 气候值。2026-12-16、2026-12-21 为初步分析，另外 11 个日期为正式分析。 |
| [NOAA 1997/98 评估](https://www.cpc.ncep.noaa.gov/products/assessments/assess_97/enso.html) 和 [NASA El Niño](https://science.nasa.gov/earth/explore/el-nino/) | 历史影响与事件时间线。行动窗口为回顾性讨论。 |
| [香港天文台月报](https://www.hko.gov.hk/en/wxinfo/pastwx/mws2026/mws202611.htm) 和 [开放资料](https://www.hko.gov.hk/en/abouthko/opendata_intro.htm) | 月报的气温与降水摘要。可选刷新获取站点气温、过去一小时最高地区雨量、次日气温和警告原文。警告缺少官方结束时间时显示未知，本机最长 15 分钟后标过期。 |
| NASA Earth Observatory, Blue Marble，经 [three-globe 2.41.12](https://cdn.jsdelivr.net/npm/three-globe@2.41.12/example/img/earth-blue-marble.jpg) 分发 | 存为原始地球底图。地貌与云色不代表某个观测日的天气。 |

## 刷新与日期

- 周表的 `coverage` 是该周中心日。2026-12-16 对应 Niño 3.4 海温 30.2°C、距平 +3.6°C。12 月 23 日 07:03:45 香港时间下载的周表与[快照](../data/ocean.json)中 1997、1998、2026 年的全部 155 条记录一致。CPC 没有提供逐行发布日期，`published` 保留为空。
- `retrieved` 是该记录的获取时间。`health.success` 和 `health.failed` 跟踪来源检查。内容相同的有效周表复查可更新获取时间，版本与有效期不变。同周校订会产生新版本。升级优先采用更新观测周，不覆盖较新缓存或已保存的同周在线校订。
- `expires` 按项目规则从周中心日 UTC 零时起算 10 天。本次快照在 2026-12-26 08:00 香港时间失效。联网失败、空表、畸形行、日期回退、未来周或过期周不会计作有效刷新。保留最后的记录和获取时间，失效时标为 `freshness=expired`，回查可见，简报排除。该时限只用于本项目复查。
- 香港次日以核查当刻 UTC+8 的下一自然日为准，按 `forecastDate` 匹配唯一记录。无匹配或重复会报来源失败。到目标日香港时间 00:00 后原记录失效。12 月 23 日实测匹配 24 日。
- 手动运行 `python3 server.py --refresh` 会强制核查周指数与香港的观测、预报、警告。网页和授权调度器请求的刷新在一分钟内合并。联网调度要在 [authorize](../skills/enso-watch/examples/brief.md) 时额外允许 `--refresh` 并保持 `run` 进程。月度诊断、日图和历史曲线随源码更新。

## 网格

[清单](../data/ocean.json)给出 13 个日期、原始 URL 和初步标志。12 月 21 日[初步文件](https://www.ncei.noaa.gov/data/sea-surface-temperature-optimum-interpolation/v2.1/access/avhrr/202612/oisst-avhrr-v02r01.20261221_preliminary.nc)于香港时间 12 月 23 日 07:04:06 获取，原文件 SHA-256 为 `ab3f86d3e163424563a1c7a3ae1243f7ac40219ab4dc50cde0d20aa1715b1c87`。按文件说明，正式分析通常约两周后替换初步分析，数值可能修订。初步文件下线后可用仓库中的对应版本图层回看当时结果。

在独立目录下载完整周表并保存为 `data`，将新增或要重建的 NetCDF 文件保存为 `YYYYMMDD.nc`，文件修改时间保留为实际下载时刻。用安装了 numpy 和 h5py 的 Python 在仓库根目录运行 `python3 -m connectors.tiles 目录路径`。工具按文件内部的 `id` 与覆盖日期验证来源版本，拒绝正式版降级、周表回退和历史缺失。未提供的历史图层原样保留。核对差异并运行测试后再提交。最新视图并列显示可用的最近周记录与最近日图，回放时以不晚于选中日的周中心日为准。

每个二进制图层为 720 行、1440 列，南到北，0 至 360 度经度，间距 0.25°。0 表示无值，其余字节按 (n − 128) / 20 还原为摄氏度。编码范围外截断，图例显示范围为 −4 至 +6°C。画面采用最近格点正射投影。区域图层只显示有来源的标记，不从周指数推算其他地区。合成经验由项目编写，只用于演示。

上游链接用于资料核查，不表示机构认可、授权预警或推荐该产品。

## Dates and reproduction

The weekly centre (`coverage`), fetch timestamp (`retrieved`) and local validity (`freshness`) are independent. The 16 December 2026 week expires at 00:00 UTC on 26 December even after an unchanged fetch. A failed check preserves the last accepted record. Expired records remain available for lookup and are excluded from briefs. Hong Kong forecasts match tomorrow in UTC+8 and expire at the start of that date.

The 16 and 21 December maps are preliminary. Final analyses can revise the values. For a rebuild, save the weekly table as `data` and the selected original NetCDF files as `YYYYMMDD.nc` with download times as file modification times. Run `python3 -m connectors.tiles DIR` with numpy and h5py. Check the manifest and grid changes. Online refresh updates the weekly record and Hong Kong feeds only.
