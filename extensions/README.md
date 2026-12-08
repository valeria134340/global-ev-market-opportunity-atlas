# 电动车销量结构与英格兰公共充电

[项目首页](../README.md) · [English summary](#english-summary) · [HTML 版源文件](index.html)

## 六国销量结构

中国 2024 年的电动乘用车销量比上年增加约 **320 万辆**，其中 **220 万辆来自插混**。以 2020 年为起点，纯电贡献约 548 万辆，插混约 468 万辆。不同的观察区间会改变对增长结构的判断。德国 2024 年纯电销量下降约 14 万辆，插混增加约 1 万辆，合计减少约 13 万辆。

[![2024 年纯电与插混销量变化](ev-powertrain-growth.png)](ev-powertrain-growth.png)

图 1　六国纯电与插混销量同比变化。中国的增量单独标注，方便读清另外五国的变化。基于 IEA 已取整的来源数据。[下载结果 CSV](vehicle_mix.csv)

## 英格兰地方公共充电

以 **2026 年 7 月 1 日**的公共充电设备和 **6 月 30 日**的在册插电乘用车进行比较。匹配的 **294 个地方行政区**中，位于中间一半的地区每千辆车有约 **30–60 台**公共充电设备，地区中位数为 **41.6**。

[![英格兰公共充电比率累计分布](england-charging-distribution.png)](england-charging-distribution.png)

图 2　纵轴显示充电比率不高于横轴数值的地区占比。合计比率为设备总数除以车辆总数后乘以 1,000。[下载结果 CSV](england_charging.csv)

**登记地与用车地可能不同。** 表里的车按登记地址归入地区。例如，租赁公司可以把车辆统一登记在总部，客户却可能在其他城市用车。温莎和梅登黑德的约 26 万辆在册插电乘用车中，约 98% 登记在企业名下。同样是 **238 台**公共充电设备，按全部在册车算是每千辆 **0.9 台**，按约 5,900 辆个人登记车算是 **40.2 台**。[英国交通部登记说明](https://www.gov.uk/government/publications/vehicles-statistics-information/vehicle-licensing-statistics-notes-and-definitions)

**再看一年前。** 从 2025 年第二季度末到 2026 年第二季度末，当地企业名下的在册插电乘用车由 **112,058** 辆增至 **254,953** 辆，个人名下由 **4,611** 辆增至 **5,916** 辆。约 **99%** 的在册净增量来自企业登记。这个变化发生在登记数据里，车辆实际使用地点仍待验证。[DfT 季度登记表 VEH0142](https://www.gov.uk/government/statistical-data-sets/vehicle-licensing-statistics-data-tables)

**还能查到什么？** 公开车辆表可以按季度、登记类别和更小的统计区追踪车辆集中登记的程度。英国政府的选址研究指出，DVLA 车辆登记库没有企业车队实际用车地点。个人登记口径可以检验比率对分母有多敏感。要估算实际公共充电需求，还需要设备利用率、功率、跨区车流和家充条件等证据。[DfT 小区域登记数据](https://www.gov.uk/government/statistical-data-sets/vehicle-licensing-statistics-data-files) · [英国政府充电选址研究](https://www.gov.uk/government/publications/charging-ahead-using-location-data-to-boost-local-ev-chargepoint-rollout/charging-ahead-using-location-data-to-boost-local-ev-chargepoint-rollout)

## 数据与复现

- 销量来自 [IEA Global EV Outlook 2025 国家数据](https://www.iea.org/data-and-statistics/data-product/global-ev-outlook-2025)，沿用项目的[开放历史样本](../DATA_SOURCES.md)。
- 英格兰使用 [DfT 公共充电表 EVCI0102](https://www.gov.uk/government/statistical-data-sets/electric-vehicle-charging-infrastructure-statistics-data-tables-evci)与 [DfT 车辆登记表 VEH0142](https://www.gov.uk/government/statistical-data-sets/vehicle-licensing-statistics-data-tables)。每张表各有 296 个地区。Barnsley 与 Sheffield 在两表中使用不同边界编码，排除在合计及比较外。[ONS Barnsley](https://www.ons.gov.uk/explore-local-statistics/areas/E08000038-barnsley) · [ONS Sheffield](https://www.ons.gov.uk/explore-local-statistics/areas/E08000039-sheffield)
- [Python 脚本](build_addenda.py)用 pandas 与 [SQLite](england_charging.sql)分别计算并核对。下载[充电 ODS](https://assets.publishing.service.gov.uk/media/6aff279ad367b3459e424029/evci0102_2026-10_EV_chargers_by_local_authority_UK.ods)与[车辆 ODS](https://assets.publishing.service.gov.uk/media/6aad561b086ce7c57b818707/veh0142.ods)，在项目根目录运行以下命令复现 CSV 和图表。

```bash
python extensions/build_addenda.py --charging path/to/evci0102.ods --vehicles path/to/veh0142.ods
```

## English summary

Plug-in hybrids accounted for about 69% of China’s electric passenger car sales increase in 2024. Battery electric cars contributed more to growth over 2020–2024. In Germany, gains in plug-in hybrid sales only partly offset falling battery electric sales in 2024.

Among 294 matched English local authorities, the middle half had about 30 to 60 public chargers per 1,000 licensed plug-in cars. In Windsor and Maidenhead, the same 238 chargers gave a rate of 0.9 using all licensed plug-in cars and 40.2 using privately kept plug-in cars alone. The statistics assign vehicles to the registered keeper’s address, which can be a company's headquarters. The example shows how the denominator affects the ratio. Charger use and travel patterns are separate inputs for site selection.

**Attribution** — IEA (2025), *Global EV Outlook 2025*, EV data by country, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Selected, reshaped and analysed by valeria134340. This is a work derived by valeria134340 from IEA material and valeria134340 is solely liable and responsible for this derived work. The derived work is not endorsed by the IEA or its Member countries in any manner.

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). England tables published by the Department for Transport using Zapmap charging and DVLA licensing data. Selected, joined and analysed by valeria134340.
