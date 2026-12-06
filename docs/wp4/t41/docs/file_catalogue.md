# File catalogue / 文件目录表

Canonical data: `data/file_catalogue.json`. CSV is exported from the same records. Source page numbers refer to the tutorial unless stated otherwise.

| ID | Purpose / 用途 | Role | Example | Required when | Source |
| --- | --- | --- | --- | --- | --- |
| rinex_observation | 接收机测量；不是卫星轨道产品 | external_input | RAW/BRST00FRA_20230100.RXO | All observation-processing cases | S2 pp.1,10,33,36,37 |
| rinex_navigation | 广播导航参数 | external_input | RAW/*.RXN | Other workflows requiring broadcast navigation; NOT used in this tutorial case | S2 pp.10,36 |
| precise_orbit | 卫星精密轨道及相关信息 | external_input | ORB/COD_20230100.PRE | Selected precise-product path | S2 pp.10,21,24,30 |
| eop_external | 外部地球定向参数 | external_input | ORB/COD_20230100.IEP | Tutorial precise orbit preparation | S2 pp.10,21,22,23 |
| eop_bernese | 给后续程序使用的内部 EOP | generated_intermediate | ORB/COD_20230100.ERP | After EOP preparation | S2 pp.21,24,32 |
| standard_orbit | 后续观测处理所用标准轨道 | generated_intermediate | ORB/COD_20230100.STD | Tutorial observation-processing path | S2 pp.24,27,29,32 |
| clock_external | 外部卫星/测站精密钟差 | external_input | OUT/COD_20230100.CLK | Only where the selected program options use external clocks; not universally required | S2 pp.10,30,31 |
| clock_internal | 由精密轨道提取、用于接收机钟同步等 | generated_intermediate | ORB/COD_20230100.CLK | Tutorial receiver-clock preparation | S2 pp.30,31,32 |
| bias_external | 码/相位相关偏差 | external_input | ORB/COD_20230100.BIA | Bias conversion stage in selected setup | S2 pp.10,31,32 |
| bias_internal | 相关信号使用的内部偏差资料 | generated_or_external | ORB/COD_20230100.OSB | Where configured by the chosen processing options | S2 pp.5,10,31,32 |
| station_coordinates | 参考历元坐标，区别于最终输出 | reference_input | STA/EXAMPLE.CRD | Coordinate propagation and reference comparison | S2 pp.10,11,18,19 |
| station_velocities | 坐标历元传播所用站速度 | reference_input | STA/EXAMPLE.VEL | Propagation from source coordinate epoch | S2 pp.10,11,18 |
| postseismic | 适用站点的震后形变 | reference_input | STA/IGS20.PSD | Applicable station/frame/epoch; not every station has a correction | S2 pp.10,18,114 |
| station_info | 名称、接收机、天线、高度及有效期 | reference_input | STA/EXAMPLE.STA | Equipment checks and configured processing | S2 pp.7,11,36,37,104 |
| abbreviations | 测站与四/两字符缩写对应 | reference_or_prepared_configuration | STA/EXAMPLE.ABB | Bernese observation/baseline naming | S2 pp.11,36 |
| session_table | 定义处理时段及 session | configuration | GEN/SESSIONS.SES | Session interpretation | S2 pp.9,15,16 |
| observation_selection | 信号类型选择及优先级 | configuration | GEN/OBSERV.SEL | Observation import/selection | S2 pp.9,37 |
| antenna_antex | 天线校准交换资料 | reference_input | GEN/I20.ATX | Preparing/updating campaign antenna corrections | S2 pp.9,11 |
| antenna_pcv | 相位中心偏移和变化改正 | reference_or_tool_prepared | GEN/ANTENNA_I20.PCV | Antenna corrections for configured setup | S2 pp.9,11,37 |
| satellite_info | 与模型配套的卫星资料 | shared_reference | ${CONFIG}/SATELLIT_I20.SAT | As referenced by program general-file settings | S2 pp.11,12 |
| ionosphere_model | HOI 改正及相应模糊度处理支持 | external_or_reference_input | ATM/HOI_20230100.ION | Selected HOI/QIF options | S2 pp.9,65,71 |
| vmf_grid | 对流层传播建模所需网格 | external_or_reference_input | GRD/VMF3_20230100.GRD | VMF3 option; alternative modelling differs | S2 pp.10,95,97 |
| ocean_loading | 海潮负荷形变改正 | reference_input | STA/EXAMPLE.BLQ | Selected loading corrections; tutorial final setup | S2 pp.11 |
| atmospheric_loading | 大气潮汐负荷形变改正 | reference_input | STA/EXAMPLE.ATL | Selected loading corrections; not tropospheric delay | S2 pp.11 |
| cluster_table | 网络分组 | configuration_or_reference | STA/EXAMPLE.CLU | Network strategy requiring clusters | S2 pp.11 |
| plate_table | 有关板块速度信息的站点分配 | reference_input | STA/EXAMPLE.PLD | Preparing applicable station motion information | S2 pp.11 |
| sinex_skeleton | 输出机构等描述信息 | configuration | GEN/SINEX_INTRO.SKL | SINEX/TRO output enabled | S2 pp.9,101,111 |
| constants | 软件常数 | shared_reference | ${MODEL}/CONST.BSW | As referenced by actual program panels | S2 pp.12 |
| datum | 大地基准定义 | shared_reference | ${CONFIG}/DATUM.BSW | As referenced by actual program panels | S2 pp.12,19 |
| leapseconds | GPS 时间/UTC 关系 | shared_reference | ${CONFIG}/GPSUTC.BSW | As referenced by actual program panels | S2 pp.12 |
| nutation | 章动模型 | shared_reference | ${MODEL}/IAU2000R06.NUT | As referenced by actual program panels | S2 pp.12,21 |
| subdaily_pole | 亚日极移模型 | shared_reference | ${MODEL}/DESAI2016.SUB | As referenced by actual program panels | S2 pp.12,21 |
| ocean_tide_model | 海潮模型 | shared_reference | ${MODEL}/OT_FES2004.TID | As referenced by actual program panels | S2 pp.12 |
| solid_tide_model | 固体潮模型 | shared_reference | ${MODEL}/TIDE2000.TPO | As referenced by actual program panels | S2 pp.12 |
| gravity | 重力场模型 | shared_reference | ${MODEL}/EGM2008_SMALL.GRV | As referenced by actual program panels | S2 pp.12 |
| atmospheric_tide_model | 大气潮汐负荷模型 | shared_reference | ${MODEL}/s1_s2_def_ce.dat | As referenced by actual program panels | S2 pp.12 |
| pole_offset | 极移偏移资料 | shared_reference | ${CONFIG}/POLOFF.POL | As referenced by actual program panels | S2 pp.12 |
| orbit_macro | 轨道模型参数定义 | shared_reference | ${CONFIG}/BOXWING.MAC | As referenced by actual program panels | S2 pp.12,26 |
| satellite_events | 卫星问题及事件记录 | shared_reference | ${CONFIG}/SAT_2023.CRX | As referenced by actual program panels | S2 pp.12,30 |
| reference_stations | 网络基准站选择 | reference_input | STA/IGS20.FIX | Tutorial datum definition | S2 pp.10,100,108 |
| reference_sigmas | 参考约束相关资料；具体用法由配置确定 | reference_input | STA/IGS20.SIG | Only when selected by program options | S2 pp.8 |
| apriori_coordinates | 当前处理历元的先验坐标 | generated_intermediate | STA/APR_20230100.CRD | Tutorial coordinate preparation | S2 pp.18,19,20 |
| binary_observations | 导入后供 Bernese 处理的观测 | generated_intermediate | OBS/BRST0100.CZH; OBS/BRST0100.CZO; OBS/BRST0100.PZH; OBS/BRST0100.PZO | Observation import | S2 pp.36,41,54 |
| baseline_observations | 基线形成及后续相位处理 | generated_intermediate | OBS/<baseline files> | Tutorial double-difference processing | S2 pp.45,49,54 |
| preliminary_estimates | 初步网络估计供有关后续步骤使用 | generated_intermediate | STA/<preliminary>.CRD; ATM/<preliminary>.TRP | Tutorial preliminary network stage | S2 pp.65,69 |
| fixed_normal_equation | 相应最终网络阶段建立的正规方程 | generated_intermediate | SOL/FIX_20230100.NQ0 | Tutorial final-network setup | S2 pp.96,97,100 |
| final_coordinates | 当期坐标解 | scientific_output | STA/FIN_20230100.CRD | Daily coordinate solution | S2 pp.106,110,111 |
| troposphere_internal | 内部对流层结果 | scientific_output | ATM/FIN_20230100.TRP | Troposphere output selected | S2 pp.101,111 |
| troposphere_sinex | 对流层交换结果 | scientific_output | ATM/FIN_20230100.TRO | TRO output selected; optional | S2 pp.101,104,111 |
| final_normal_equation | 日解正规方程 | scientific_output | SOL/FIN_20230100.NQ0 | As selected in daily solution options | S2 pp.110,111 |
| reduced_normal_equation | 消去有关参数后的简化正规方程 | scientific_output | SOL/RED_20230100.NQ0 | Optional reduced-solution extension | S2 pp.111,113 |
| coordinate_sinex | 坐标/正规方程交换文件 | scientific_output | <output configured in ADDNEQ2> | SINEX output selected | S2 pp.111,112,113 |
| pcf | 脚本、依赖、选项目录和流程变量 | processing_configuration | ${U}/PCF/<selected>.PCF | Automated BPE execution | S2 pp.84,85,86 |
| program_options | 具体处理程序的选项 | processing_configuration | ${U}/OPT/<option directory>/<program input> | As referenced by PCF/program | S2 pp.84,85 |
| processing_scripts | 调用具体处理程序 | processing_dependency | <actual script directory> | Referenced BPE steps | S2 pp.84,85 |
| runtime_logs | 真实执行状态与错误 | execution_evidence | BPE/<protocol>; OUT/<program output> | Actual run only | S2 pp.19,84 |
