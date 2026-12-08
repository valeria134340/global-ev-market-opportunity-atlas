# 六国电动乘用车市场与公共充电

**六国市场对比（2020–2024 年）与英格兰地方充电观察（2026 年 7 月）**

[English overview](README.md#english) · [英文报告网页源文件](report/index.html) · [Power BI 下载](power-bi/EV_Market_Dashboard_Open.pbix)

## 市场规模、渗透率与充电密度

2024 年，中国电动乘用车销量约 **1,130 万辆**，居样本六国首位，同比约增 **39.5%**。挪威的销量渗透率最高，电动乘用车占当年新车销量的 **92%**。销量反映市场规模，渗透率反映电动车在新车市场的普及程度。

2020 到 2024 年，六个市场的公共充电点位都在增加。其中五国的**每千辆电动乘用车公共充电点位数**下降，法国是唯一上升的市场。美国的充电建设依然在增长，但电动车保有量增长得更快。

## 六国趋势对比

| 电动车市场 | 公共充电 |
| --- | --- |
| [![六国电动车销量渗透率，2020–2024](report/sales-share.png)](report/sales-share.png) | [![每千辆电动车的公共充电点位数，2020–2024](report/charging-density.png)](report/charging-density.png) |
| [![2024 年电动车销量同比](report/sales-growth.png)](report/sales-growth.png) | [![2024 年公共充电点位与车队保有量同比](report/charging-growth.png)](report/charging-growth.png) |

### 纯电与插混的销量贡献

中国 2024 年电动乘用车销量同比增加约 **320 万辆**，其中**插混增加 220 万辆，纯电增加 100 万辆**。如果以 2020 年为起点，纯电的销量增量约为 548 万辆，高于插混的 468 万辆。比较市场增长时，观察区间会影响对车型贡献的判断。[六国销量分解图与数据](extensions/README.md#六国销量结构)

## 法美充电密度的年度变化

法国每千辆车的公共充电点位从 2020 年的 **78.0** 升到 2024 年的 **86.9**，美国从 **56.3** 降到 **30.6**。终点相差很大，但法国也曾回落。用 [SQLite 查询](sql/france_us_drilldown.sql) 按国家取上年值，再对比两个增速和密度变化。

| 市场 | 年份 | 公共点位同比 | 电动车保有量同比 | 每千辆车的点位变化 |
| --- | ---: | ---: | ---: | ---: |
| 法国 | 2023 | +30.8% | +49.5% | −10.9 |
| 法国 | 2024 | +27.7% | +11.5% | +11.1 |
| 美国 | 2023 | +24.0% | +59.5% | −9.5 |
| 美国 | 2024 | +20.6% | +31.2% | −2.7 |

2023 年两国密度都下滑，也是美国样本期内降幅最大的一年。2024 年法国公共点位增速超过保有量增速，密度回升。美国在 2021–2024 年每一年都是保有量增得更快。[完整逐年结果（英文）](SQL_CASE.md)

### 英格兰地方充电与车辆登记

2026 年 7 月的英格兰地方数据覆盖 **294 个可匹配的行政区**。按充电比率排序，位于中间一半的地区每千辆在册插电乘用车有约 **30–60 台**公共充电设备。温莎和梅登黑德约 98% 的在册插电乘用车登记在企业名下。按全部登记车辆计算，比率为 **0.9**。改用个人登记车辆作分母，比率升至 **40.2**。因此，用地方比率筛查选址时，值得先核查车辆登记地和实际用车地是否一致。[英格兰分布图、数据与 SQL](extensions/README.md#英格兰地方公共充电)

## 数据来源、指标口径与验证

- **数据来源**：IEA《Global EV Outlook 2025》国家数据包（CC BY 4.0）。取六国 2020–2024 年历史数据，整理为 30 条国家年度记录，包含 240 个来源数值。工作簿版本与镜像说明见[数据说明](DATA_SOURCES.md)。
- **指标**：销量和保有量分别汇总纯电与插混乘用车。销量渗透率沿用 IEA 发布值。公共充电密度 = 公共慢充与快充点位合计 ÷ 电动乘用车保有量 × 1,000。
- **验证**：检查国家年度组合、缺失值、比例范围及分母。用 SQLite 与 pandas 分别计算六国汇总和法美逐年结果并核对。运行 `python atlas.py` 可复现。[质量检查 SQL](sql/quality_checks.sql)
- **英格兰地方口径**：用英国交通部 2026 年 7 月 1 日的公共充电设备数和 6 月 30 日的在册插电乘用车数计算。两张表按行政区代码匹配，因边界编码不同排除两个地区。这组数据独立于六国的 IEA 历史序列。[来源、许可与复现](extensions/README.md#数据与复现)

## 研究意义与局限

销量、渗透率和充电密度可以帮助选出值得进一步研究的市场。评估车主的实际充电体验，还需要看点位地理分布、功率、可用性和家充条件。这组对比只描述趋势，无法说明充电建设是否推动了销量增长。

**Data attribution** — IEA (2025), *Global EV Outlook 2025*, EV data by country, [product page](https://www.iea.org/data-and-statistics/data-product/global-ev-outlook-2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Extracted, reshaped and analysed by valeria134340. This is a work derived by valeria134340 from IEA material and valeria134340 is solely liable and responsible for this derived work. The derived work is not endorsed by the IEA or its Member countries in any manner.
