#!/bin/bash
set -e
SRC=RINEX057/MEDI00ITA_R_20260570000_01D_30S_MO
N=MEDI00ITA_R_20260570000_01D_30S_MO
mkdir -p seeded_errors
cd seeded_errors

# E01: truncated RINEX (file cut in the middle)
mkdir -p E01 && head -c 3000000 ../$SRC.rnx > E01/$N.rnx

# E02: corrupted archive (gz cut in half)
mkdir -p E02 && head -c 1000000 ../$SRC.crx.gz > E02/$N.crx.gz

# E03: empty file
mkdir -p E03 && : > E03/$N.rnx

# E04: file name says day 058, content is day 057
mkdir -p E04 && cp ../$SRC.rnx E04/MEDI00ITA_R_20260580000_01D_30S_MO.rnx

# E05: old 8-char RINEX 2 style name, RINEX 3 content
mkdir -p E05 && cp ../$SRC.rnx E05/MEDI0570.26O

# E06: header says 1 s interval, data is 30 s
mkdir -p E06 && sed '1,200s/30\.000\(.*INTERVAL\)/ 1.000\1/' ../$SRC.rnx > E06/$N.rnx

# E07: only MEDI present, TORI requested but missing
mkdir -p E07 && cp ../$SRC.rnx E07/$N.rnx

# E08: station name in header differs from file name
mkdir -p E08 && sed '1,200s/MEDI00ITA/XXXX00ITA/' ../$SRC.rnx > E08/$N.rnx

# E09: data gap (epochs from 06:00 to 08:59 removed)
mkdir -p E09 && awk '/END OF HEADER/{h=1} h && $1==">"{s=($5>=6 && $5<9)} !s{print}' ../$SRC.rnx > E09/$N.rnx

# E10: clock product of wrong day (059 instead of 057)
mkdir -p E10 && cp ../../Products/060/COD0OPSFIN_20260590000_01D_30S_CLK.CLK.gz E10/ 2>/dev/null || mkdir -p E10

cat > GROUND_TRUTH.csv <<'CSV'
id,what_was_done,expected_finding,expected_severity
E01,RINEX truncated,file incomplete / ends early,blocking
E02,gz archive corrupted,cannot decompress / checksum error,blocking
E03,empty file,file empty,blocking
E04,name date 058 but data 057,name-content date mismatch,blocking
E05,RINEX2-style name with RINEX3 content,name does not match format,warning
E06,header INTERVAL=1 s but data 30 s,sampling mismatch header vs data,warning
E07,TORI requested but no file,missing station file,blocking
E08,header marker differs from file name,station name mismatch,warning
E09,epochs 06:00-09:00 removed,data gap,warning
E10,clock file of day 059 used for day 057,product date mismatch,blocking
CSV
echo "Done. Created in: $(pwd)"
