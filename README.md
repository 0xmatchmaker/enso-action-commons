# 厄尔尼诺观测站 ENSO Observatory

一个**中文优先、全球多维度**的厄尔尼诺个人行动驾驶舱开源项目。它把中国及东亚降水放在重点位置，同时把全球观测和研究信号翻译成个人可以理解、可以完成的准备行动。

> 当前状态：MVP（可运行的个人行动驾驶舱 + 可追溯数据结构）
>
> 数据快照：2026-12-21。样例记录只用于演示，不代表实时预报。

## 设计方向

观测台首先服务一个具体的人。用户可以选择自己的观察点和最关心的暴露面，看到当前态势、推演路径、观察指标和按时间拆分的行动队列。行动提示优先采用低成本、可复用的天气韧性准备，不用恐惧叙事制造紧迫感。

## 项目边界

- 每条记录都标出原始来源、来源类型、观测或发布时段，以及本项目更新时间。
- 项目展示“已观测到的现象”“机构预测”“历史研究结果”三类信息，并明确区分。
- 本项目**不自行完成科学归因或可信度评级**。是否能够归因于厄尔尼诺，应回到原始研究、机构诊断或数据方法中判断。
- 当前样例数据是公开资料的人工整理快照。自动抓取、质量检查和历史回溯属于后续路线图。

## 运行示例

需要 Python 3。仓库根目录执行：

```bash
python3 -m http.server 8000
```

浏览器打开 <http://localhost:8000/app/>。驾驶舱会读取仓库中的 `data/observations.json` 和 `data/sources.json`。直接双击 `app/index.html` 可能因浏览器的跨域限制无法加载数据。

## 首版已实现

- 中文优先的个人行动驾驶舱布局
- 个人观察点、暴露面和准备度进度
- “今天、本周、本月”的行动队列
- 降雨波动、湿热累积和信息不确定三条推演路径
- 观测、预测、历史研究三种信息状态
- 数据更新时间、原始来源和来源类型展示
- 中国及东亚降水专题入口
- 无框架、无构建步骤的基础示例，方便贡献者运行和修改
- MIT 代码许可、贡献指南和可认领路线图

## 数据与研究来源

来源登记集中在 [`data/sources.json`](data/sources.json)，每条观测通过 `source_id` 关联。首版使用的原始出处包括：

- [NOAA CPC ENSO Diagnostic Discussion](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml)
- [NOAA NCEI Global Climate at a Glance / Monthly Report](https://www.ncei.noaa.gov/access/monitoring/monthly-report/global/202611)
- [香港天文台 2026 年 11 月月报](https://www.hko.gov.hk/en/wxinfo/pastwx/mws2026/mws202611.htm)
- [Wen et al. (2015), Climate Dynamics](https://doi.org/10.1007/s00382-015-2605-2)
- [Wen et al. (2020), International Journal of Climatology](https://doi.org/10.1002/joc.6964)
- [Kim et al. (2016), Climate Dynamics](https://doi.org/10.1007/s00382-016-3473-0)
- [Zhang et al. (2020), Frontiers in Earth Science](https://doi.org/10.3389/feart.2020.595548)
- [Jiang et al. (2021), Atmosphere](https://doi.org/10.3390/atmos12020140)
- [Feng et al. (2014), Journal of Climate](https://doi.org/10.1175/JCLI-D-13-00015.1)
- [Chou et al. (2009), Journal of Climate](https://doi.org/10.1175/2008JCLI2649.1)
- [Wang et al. (2021), Journal of Climate](https://doi.org/10.1175/JCLI-D-20-0747.1)

此前可借鉴的开源组件也登记在来源文件中，包括 [El Niño Atlas](https://github.com/AlKhourdajie/El_Nino_Atlas)、[ENSOwatch](https://github.com/Kripankc/el-nino-drought-agent) 和 [Barkley El Niño](https://github.com/mmwangONC/barkley-el-nino)。这些项目是参考与待整合对象，不代表本仓库已经复用其代码或数据。

## 贡献方式

请先阅读 [`CONTRIBUTING.md`](CONTRIBUTING.md)。欢迎贡献数据适配器、中文界面、东亚降水验证、文档和测试。每一条新数据至少需要提供：

1. 原始来源 URL 或 DOI
2. 数据或文章的发布日期、覆盖时段和本次抓取时间
3. 单位、空间范围和处理步骤
4. 这是观测、预测还是历史研究结果
5. 对尚未完成的科学归因，明确写成“待原始研究支持”

## 路线图

详见 [`ROADMAP.md`](ROADMAP.md)。第一批可认领工作包括 NOAA/ERA5 数据适配器、中国区域降水图层、自动来源检查、数据字典和中英双语界面。路线图把已实现与待做分开，欢迎用 Issue 认领。

## 许可

代码采用 [MIT License](LICENSE)。数据和外部资料仍受各自来源的许可、条款和引用要求约束。本仓库不重新发布尚未确认再分发许可的原始数据文件，只保存来源链接和必要的演示摘要。
