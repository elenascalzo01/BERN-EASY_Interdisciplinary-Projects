# File catalogue

Canonical data: `data/file_catalogue.json`. CSV is exported from the same records. Source page numbers refer to the tutorial unless stated otherwise.

| ID | Purpose | Role | Example | Required when | Source |
| --- | --- | --- | --- | --- | --- |
| rinex_observation | Measurements recorded by receivers; not a satellite orbit product | external_input | RAW/BRST00FRA_20230100.RXO | All observation-processing cases | S2 pp.1,10,33,36,37 |
| rinex_navigation | Broadcast navigation parameters | external_input | RAW/*.RXN | Other workflows requiring broadcast navigation; NOT used in this tutorial case | S2 pp.10,36 |
| precise_orbit | Precise satellite orbits and related information | external_input | ORB/COD_20230100.PRE | Selected precise-product path | S2 pp.10,21,24,30 |
| eop_external | External Earth orientation parameters | external_input | ORB/COD_20230100.IEP | Tutorial precise orbit preparation | S2 pp.10,21,22,23 |
| eop_bernese | Internal EOP for subsequent processing programs | generated_intermediate | ORB/COD_20230100.ERP | After EOP preparation | S2 pp.21,24,32 |
| standard_orbit | Standard orbits used in subsequent observation processing | generated_intermediate | ORB/COD_20230100.STD | Tutorial observation-processing path | S2 pp.24,27,29,32 |
| clock_external | External precise satellite or station clock corrections | external_input | OUT/COD_20230100.CLK | Only where the selected program options use external clocks; not universally required | S2 pp.10,30,31 |
| clock_internal | Satellite clocks extracted from precise orbit products, for receiver clock synchronization and related processing | generated_intermediate | ORB/COD_20230100.CLK | Tutorial receiver-clock preparation | S2 pp.30,31,32 |
| bias_external | Code and phase bias information | external_input | ORB/COD_20230100.BIA | Bias conversion stage in selected setup | S2 pp.10,31,32 |
| bias_internal | Internal bias information for the relevant signals | generated_or_external | ORB/COD_20230100.OSB | Where configured by the chosen processing options | S2 pp.5,10,31,32 |
| station_coordinates | Coordinates at a reference epoch, distinct from final output coordinates | reference_input | STA/EXAMPLE.CRD | Coordinate propagation and reference comparison | S2 pp.10,11,18,19 |
| station_velocities | Station velocities used to propagate coordinates between epochs | reference_input | STA/EXAMPLE.VEL | Propagation from source coordinate epoch | S2 pp.10,11,18 |
| postseismic | Post-seismic deformation for applicable stations | reference_input | STA/IGS20.PSD | Applicable station/frame/epoch; not every station has a correction | S2 pp.10,18,114 |
| station_info | Station names, receivers, antennas, heights and validity intervals | reference_input | STA/EXAMPLE.STA | Equipment checks and configured processing | S2 pp.7,11,36,37,104 |
| abbreviations | Mapping between stations and their four-character or two-character abbreviations | reference_or_prepared_configuration | STA/EXAMPLE.ABB | Bernese observation/baseline naming | S2 pp.11,36 |
| session_table | Definition of processing periods and sessions | configuration | GEN/SESSIONS.SES | Session interpretation | S2 pp.9,15,16 |
| observation_selection | Selection and priority of observation signal types | configuration | GEN/OBSERV.SEL | Observation import/selection | S2 pp.9,37 |
| antenna_antex | Exchange-format antenna calibration information | reference_input | GEN/I20.ATX | Preparing/updating campaign antenna corrections | S2 pp.9,11 |
| antenna_pcv | Antenna phase center offset and variation corrections | reference_or_tool_prepared | GEN/ANTENNA_I20.PCV | Antenna corrections for configured setup | S2 pp.9,11,37 |
| satellite_info | Satellite information consistent with the selected models | shared_reference | ${CONFIG}/SATELLIT_I20.SAT | As referenced by program general-file settings | S2 pp.11,12 |
| ionosphere_model | Support for higher-order ionospheric corrections and the relevant ambiguity processing | external_or_reference_input | ATM/HOI_20230100.ION | Selected HOI/QIF options | S2 pp.9,65,71 |
| vmf_grid | Grids used for tropospheric propagation modelling | external_or_reference_input | GRD/VMF3_20230100.GRD | VMF3 option; alternative modelling differs | S2 pp.10,95,97 |
| ocean_loading | Ocean tidal loading displacement corrections | reference_input | STA/EXAMPLE.BLQ | Selected loading corrections; tutorial final setup | S2 pp.11 |
| atmospheric_loading | Atmospheric tidal loading displacement corrections | reference_input | STA/EXAMPLE.ATL | Selected loading corrections; not tropospheric delay | S2 pp.11 |
| cluster_table | Grouping of stations within the network | configuration_or_reference | STA/EXAMPLE.CLU | Network strategy requiring clusters | S2 pp.11 |
| plate_table | Station assignments for the relevant tectonic plate velocity information | reference_input | STA/EXAMPLE.PLD | Preparing applicable station motion information | S2 pp.11 |
| sinex_skeleton | Descriptive metadata such as the producing institution | configuration | GEN/SINEX_INTRO.SKL | SINEX/TRO output enabled | S2 pp.9,101,111 |
| constants | Software constants | shared_reference | ${MODEL}/CONST.BSW | As referenced by actual program panels | S2 pp.12 |
| datum | Geodetic datum definitions | shared_reference | ${CONFIG}/DATUM.BSW | As referenced by actual program panels | S2 pp.12,19 |
| leapseconds | Relationship between GPS time and UTC | shared_reference | ${CONFIG}/GPSUTC.BSW | As referenced by actual program panels | S2 pp.12 |
| nutation | Nutation model | shared_reference | ${MODEL}/IAU2000R06.NUT | As referenced by actual program panels | S2 pp.12,21 |
| subdaily_pole | Subdaily polar motion model | shared_reference | ${MODEL}/DESAI2016.SUB | As referenced by actual program panels | S2 pp.12,21 |
| ocean_tide_model | Ocean tide model | shared_reference | ${MODEL}/OT_FES2004.TID | As referenced by actual program panels | S2 pp.12 |
| solid_tide_model | Solid Earth tide model | shared_reference | ${MODEL}/TIDE2000.TPO | As referenced by actual program panels | S2 pp.12 |
| gravity | Gravity field model | shared_reference | ${MODEL}/EGM2008_SMALL.GRV | As referenced by actual program panels | S2 pp.12 |
| atmospheric_tide_model | Atmospheric tidal loading model | shared_reference | ${MODEL}/s1_s2_def_ce.dat | As referenced by actual program panels | S2 pp.12 |
| pole_offset | Pole offset information | shared_reference | ${CONFIG}/POLOFF.POL | As referenced by actual program panels | S2 pp.12 |
| orbit_macro | Orbit model parameter definitions | shared_reference | ${CONFIG}/BOXWING.MAC | As referenced by actual program panels | S2 pp.12,26 |
| satellite_events | Records of satellite problems and events | shared_reference | ${CONFIG}/SAT_2023.CRX | As referenced by actual program panels | S2 pp.12,30 |
| reference_stations | Selection of network reference stations | reference_input | STA/IGS20.FIX | Tutorial datum definition | S2 pp.10,100,108 |
| reference_sigmas | Reference constraint information; exact use depends on the configuration | reference_input | STA/IGS20.SIG | Only when selected by program options | S2 pp.8 |
| apriori_coordinates | A priori coordinates at the current processing epoch | generated_intermediate | STA/APR_20230100.CRD | Tutorial coordinate preparation | S2 pp.18,19,20 |
| binary_observations | Imported observations for Bernese processing | generated_intermediate | OBS/BRST0100.CZH; OBS/BRST0100.CZO; OBS/BRST0100.PZH; OBS/BRST0100.PZO | Observation import | S2 pp.36,41,54 |
| baseline_observations | Observations for baseline formation and subsequent phase processing | generated_intermediate | OBS/<baseline files> | Tutorial double-difference processing | S2 pp.45,49,54 |
| preliminary_estimates | Preliminary network estimates used by relevant subsequent steps | generated_intermediate | STA/<preliminary>.CRD; ATM/<preliminary>.TRP | Tutorial preliminary network stage | S2 pp.65,69 |
| fixed_normal_equation | Normal equations formed during the corresponding final network stage | generated_intermediate | SOL/FIX_20230100.NQ0 | Tutorial final-network setup | S2 pp.96,97,100 |
| final_coordinates | Coordinate solution for the processing epoch | scientific_output | STA/FIN_20230100.CRD | Daily coordinate solution | S2 pp.106,110,111 |
| troposphere_internal | Internal troposphere results | scientific_output | ATM/FIN_20230100.TRP | Troposphere output selected | S2 pp.101,111 |
| troposphere_sinex | Exchange-format troposphere results | scientific_output | ATM/FIN_20230100.TRO | TRO output selected; optional | S2 pp.101,104,111 |
| final_normal_equation | Daily solution normal equations | scientific_output | SOL/FIN_20230100.NQ0 | As selected in daily solution options | S2 pp.110,111 |
| reduced_normal_equation | Reduced normal equations after eliminating selected parameters | scientific_output | SOL/RED_20230100.NQ0 | Optional reduced-solution extension | S2 pp.111,113 |
| coordinate_sinex | Coordinate and normal-equation exchange file | scientific_output | <output configured in ADDNEQ2> | SINEX output selected | S2 pp.111,112,113 |
| pcf | Scripts, dependencies, option directories and workflow variables | processing_configuration | ${U}/PCF/<selected>.PCF | Automated BPE execution | S2 pp.84,85,86 |
| program_options | Options for individual processing programs | processing_configuration | ${U}/OPT/<option directory>/<program input> | As referenced by PCF/program | S2 pp.84,85 |
| processing_scripts | Invocation of individual processing programs | processing_dependency | <actual script directory> | Referenced BPE steps | S2 pp.84,85 |
| runtime_logs | Actual execution status and errors | execution_evidence | BPE/<protocol>; OUT/<program output> | Actual run only | S2 pp.19,84 |
