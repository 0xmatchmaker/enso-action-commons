# 2027 · 全球风险预测与极端情景演练

[全球预测地图](global-outlook/Global-Outlook.html) · [极端情景演练](global-stress/Extreme-2027.html) · [预测检查表](global-outlook/Checkpoints.csv) · [压力测试表](global-stress/Stress-checks.csv)

在 GitHub 文件页点 **Download raw file**，然后用浏览器打开下载的 HTML。每个文件内含全部展示数据，无需安装或登录。两页均可切换中文、英语、西班牙语和打印 PDF。网页仅在当前页面保留输入，刷新前请单独导出复核记录与个人经验。请勿将个人经验文件提交到 GitHub。

**2027 年 1 月 2 日的判断**　地图保存了 17 个观察对象和核验条件。演练单从六条高后果路径出发，列出提前行动和降级条件。第 3 页可测试产地与运输延误如何影响补给。严重情景未经概率校准，不能据此认定当地受灾。请遵循当地主管机构发布的预警和避险指令。两页均未接入实时通知。

## English

Use **Download raw file** on the [outlook](global-outlook/Global-Outlook.html) or [scenario exercise](global-stress/Extreme-2027.html). Open the saved HTML in a browser, select English and print to PDF if desired. Each file works offline. The 2 January 2027 edition preserves 17 forecasts alongside a separate exercise on six severe scenarios. On page 3, enter stock coverage, lead time, delays and overlapping days. These are uncalibrated scenarios. Follow official local alerts. No alerts or data are sent automatically. Export checks locally before reloading and keep personal accounts out of Git.

## Español

En el [mapa](global-outlook/Global-Outlook.html) o el [simulacro](global-stress/Extreme-2027.html), seleccione **Download raw file**, abra el HTML guardado y elija Español. Ambos archivos funcionan sin conexión y se pueden imprimir en PDF. La edición del 2 de enero de 2027 conserva 17 previsiones y analiza por separado seis escenarios graves. En la página 3 puede calcular el margen de entrega sin duplicar días de demora. Son escenarios sin calibrar. Siga las alertas oficiales locales. No se envían avisos ni datos automáticamente. Exporte las verificaciones antes de recargar y mantenga los relatos personales fuera de Git.

## 来源与复算 · Sources and reproducibility

- [预测口径](global-outlook/README.md) · [压力测试方法](global-stress/README.md) · [机构链接和日期](global-outlook/sources.json)
- [NASA POWER](https://power.larc.nasa.gov/) provided the MERRA-2 and GEOS-IT inputs for the derived seasonal values and weekly summaries. Data accessed 2027-01-02. Individual observation publication dates were unavailable. The project chose the sample points and thresholds. A grid cell cannot establish crop loss or flood damage.
- [Natural Earth](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/) provided the [public-domain](https://www.naturalearthdata.com/about/terms-of-use/) 1:110m land outlines. The scenario text is an original summary with links to forecasts. Providers retain their respective rights.

从仓库根目录执行以下命令。Python 3.10+，仅用标准库。第一条在临时目录离线重建并运行两套测试，后两条在各自目录重新生成 HTML 和 CSV，请将人工填写的表格另存。

Run from the repository root with Python 3.10+. The first command tests both editions in a temporary directory. The other commands regenerate the bundled HTML and CSV files. Save completed worksheets elsewhere.

```sh
python3 -m unittest discover -s tests -p test_global_pilots.py -v
python3 pilots/global-outlook/build.py
python3 pilots/global-stress/build_stress.py
```
