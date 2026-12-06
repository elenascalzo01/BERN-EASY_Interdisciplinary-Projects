# Tutorial workflow / 教程流程地图

This is a stage-level tutorial map. It is not RNX2SNX.PCF, an executable workflow, a scheduling plan or a claim that the system ran.

研究流程已选为 INTRO 教程区域网；项目第一版流程尚未由团队确认。2023-01-10 是研究日期，不代表所有文件已取得。多日重复性与可选交换输出单独列出。

| Step | Purpose | Programs | Input type IDs | Output type IDs | Depends on | Scope | Source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S01 | 设置 Campaign 和处理 session | Bernese menu/environment | session_table | Updates/reports; see notes | None | core_daily | S2 pp.15,16,17 |
| S02 | 传播先验坐标到当前历元 | COOVEL | station_coordinates, station_velocities, postseismic, datum | apriori_coordinates | S01 | core_daily | S2 pp.18,19,20 |
| S03 | 准备内部 EOP | POLUPD | eop_external, nutation, subdaily_pole | eop_bernese | S01 | core_daily | S2 pp.21,22,23 |
| S04 | 生成标准轨道 | ORBGEN | precise_orbit, eop_bernese, satellite_info, orbit_macro | standard_orbit | S03 | core_daily | S2 pp.24,26,27,29 |
| S05 | 提取卫星钟差 | SATCLK2 | precise_orbit | clock_internal | S01 | core_daily | S2 pp.30,31,32 |
| S06 | 转换偏差产品 | BIA2OSB | bias_external | bias_internal | S01 | core_daily | S2 pp.31,32 |
| S08 | 可选观测可用性统计 | RNXGRA | rinex_observation | Updates/reports; see notes | S01 | optional_statistics | S2 pp.33,34,35 |
| S09 | 导入 RINEX 观测 | RXOBV3 | rinex_observation, station_info, abbreviations, observation_selection, antenna_pcv, satellite_info | binary_observations | S01 | core_daily | S2 pp.36,37,38,39,40,41 |
| S10 | 接收机钟同步 | CODSPP | binary_observations, apriori_coordinates, standard_orbit, clock_internal, bias_internal | Updates/reports; see notes | S02, S04, S05, S06, S09 | core_daily | S2 pp.41,42,43,44 |
| S11 | 形成基线 | SNGDIF | binary_observations, abbreviations | baseline_observations | S10 | core_daily | S2 pp.45,46,47,48 |
| S12 | 相位基线预处理 | MAUPRP | baseline_observations, standard_orbit, apriori_coordinates, antenna_pcv, bias_internal | Updates/reports; see notes | S11 | core_daily | S2 pp.49,50,51,52,53,54 |
| S13A | 残差筛查及标记 | GPSEST, RESRMS, SATMRK | baseline_observations, standard_orbit, apriori_coordinates, station_info, antenna_pcv | Updates/reports; see notes | S12 | core_daily | S2 pp.55,56,57,58,59,60,61,62,63,64 |
| S13 | 首次网络解 | GPSEST | baseline_observations, apriori_coordinates, standard_orbit, ionosphere_model, station_info | preliminary_estimates | S13A | core_daily | S2 pp.65,66,67,68,69 |
| S14 | 模糊度处理 | GPSEST, BPE ambiguity scripts where selected | baseline_observations, preliminary_estimates, bias_internal, ionosphere_model, antenna_pcv | Updates/reports; see notes | S13 | core_daily | S2 pp.70,71,80,84,85,86,87,92 |
| S15 | 最终网络阶段建立正规方程 | GPSEST | baseline_observations, standard_orbit, eop_bernese, apriori_coordinates, station_info, antenna_pcv, vmf_grid, ocean_loading, atmospheric_loading | fixed_normal_equation | S14 | core_daily | S2 pp.95,96,97,98,99,100 |
| S16 | 日解及基准约束 | ADDNEQ2 | fixed_normal_equation, reference_stations, station_info, sinex_skeleton | final_coordinates, final_normal_equation, troposphere_internal, troposphere_sinex | S15 | core_daily | S2 pp.100,101,102,103,104,105 |
| S17 | 检查基准站坐标 | HELMR1 | final_coordinates, station_coordinates | Updates/reports; see notes | S16 | core_daily | S2 pp.106,107,108 |
| S18 | 多日重复性检查 | COMPAR2 | final_coordinates | Updates/reports; see notes | S17 | multi_session_extension | S2 pp.108,109,110 |
| S19 | 缩减日解及 SINEX 输出 | ADDNEQ2 | final_normal_equation, final_coordinates, sinex_skeleton | reduced_normal_equation, coordinate_sinex | S16 | optional_output_extension | S2 pp.110,111,112,113 |

## Logical stages
```mermaid
flowchart TD
  A["Session and inputs"] --> B["Coordinates / orbit / clock / bias preparation"]
  A --> C["RINEX import"]
  B --> D["Clock and baseline preprocessing"]
  C --> D
  D --> E["Screening and initial network solution"]
  E --> F["Ambiguity treatment"]
  F --> G["Final network and daily solution"]
  G --> H["Reference-site checks"]
  G --> I["Optional reduced/SINEX outputs"]
  H --> J["Multi-day comparison when available"]
```

## Notes / 限定
- **S01**: Context includes selected station list, date, systems, reference choices and paths; this is not executable configuration.
- **S02**: PSD applied only where applicable.
- **S03**: Use actual program options for the full input specification.
- **S04**: Full model references are selected by actual program options; list is a research summary, not exhaustive command input.
- **S05**: Use actual program options for the full input specification.
- **S06**: May reuse a reviewed compatible internal product instead; required route must be confirmed.
- **S08**: Optional tutorial statistics; later program validation cannot infer actual pass from this map.
- **S09**: No mandatory dependency on optional S08; exact panel inputs need the real setup.
- **S10**: Processing can update observation records; no invented new filename is declared.
- **S11**: Baseline strategy and exact outputs from settings.
- **S12**: Updates/flags observations; exact processing options are not prescribed here.
- **S13A**: A grouped research stage; actual internal substeps/iterations must be read from configuration.
- **S13**: Float solution; not the final accepted coordinates.
- **S14**: QIF/short-baseline and other strategies depend on baseline/setup; TUTORIAL.PCF is this exercise subset.
- **S15**: VMF grids only with VMF option; options may use alternate atmosphere model. Some inputs are conditional per catalogue.
- **S16**: Troposphere exports and skeleton conditional on output options; not all declared outputs mandatory.
- **S17**: A failed reference check may require revising constraints and rerunning S16; remediation loop is prose, not automatic DAG execution.
- **S18**: Requires multiple daily solutions; not available from one day. Account for epoch/velocity effects.
- **S19**: Only if selected; exact fields and outputs depend on the target setup.

## BERN-EASY boundary
B2 orchestrates B3-B7. Proposed application preparation includes acquisition, restoration and inventory. Whether B4 or the selected BPE copies/imports/converts each file must be agreed. B6 configuration preparation is distinct from checking input content. B7 execution/collection is future integration, not delivered here.

A required_when condition is prose awaiting a production policy. Do not treat every listed input/output as unconditional or execute this JSON. General/shared configuration references are summarised and not exhaustive.
