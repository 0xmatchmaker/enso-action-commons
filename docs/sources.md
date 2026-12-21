# 资料来源与复现

网页与 Skill 使用同一服务。基础目录记录在 [sources.json](../data/sources.json)。数据抓取日期为 2026-12-21。公开客户端按地区和记录版本查证。外部资料不随项目代码重新许可。

| 资料 | 使用方式 |
| --- | --- |
| [NOAA CPC 2026 年 12 月诊断](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_disc_dec2026/ensodisc.shtml) | 11 月观测与一季度展望分别呈现。固定版本不随首页刷新变成新诊断。 |
| [NOAA CPC 周指数](https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for) | 1991–2020 基准。每行提取 Niño 3.4 的周距平与周海温。周值与日图的统计口径不同。 |
| [NOAA NCEI OISST v2.1](https://doi.org/10.25921/RE9P-PT57) | 各日文件的 anom，基于文件说明中的 1971–2000 气候值。2026-12-16 为初步数据。 |
| [NOAA 1997/98 评估](https://www.cpc.ncep.noaa.gov/products/assessments/assess_97/enso.html) 和 [NASA El Niño](https://science.nasa.gov/earth/explore/el-nino/) | 历史影响与事件时间线。行动窗口为回顾性讨论。 |
| [香港天文台月报](https://www.hko.gov.hk/en/wxinfo/pastwx/mws2026/mws202611.htm) 和 [开放资料](https://www.hko.gov.hk/en/abouthko/opendata_intro.htm) | 月报的气温与降水摘要。可选刷新获取站点气温、过去一小时最高地区雨量、次日气温和警告原文。警告缺少官方结束时间时显示未知，本机最长 15 分钟后标过期。 |
| NASA Earth Observatory, Blue Marble，经 [three-globe 2.41.12](https://cdn.jsdelivr.net/npm/three-globe@2.41.12/example/img/earth-blue-marble.jpg) 分发 | 存为原始地球底图。地貌与云色不代表某个观测日的天气。 |

## 网格

[data/ocean.json](../data/ocean.json) 列出每个日期、原始文件 URL 与初步标志。下载这 12 个文件到同一目录，以 YYYYMMDD.nc 命名，将周表保存为 data。在有 numpy、h5py 的 Python 环境运行 `python3 connectors/tiles.py 目录路径`。上游可能以最终数据替换初步文件，复现时需记录版本。

每个二进制图层为 720 行、1440 列，南到北，0 至 360 度经度，间距 0.25°。0 表示无值，其余字节按 (n − 128) / 20 还原为摄氏度。编码范围外截断，图例显示范围为 −4 至 +6°C。画面采用最近格点正射投影。区域图层只显示有来源的标记，不从周指数推算其他地区。合成经验由项目编写，只用于演示。

上游链接用于资料核查，不表示机构认可、授权预警或推荐该产品。
