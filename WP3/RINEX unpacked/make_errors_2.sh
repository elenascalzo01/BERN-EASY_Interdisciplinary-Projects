#!/bin/bash
set -e
SRC=RINEX060/NRC100CAN_R_20260600000_01D_30S_MO
N=NRC100CAN_R_20260600000_01D_30S_MO
P=../../Products/060
cd seeded_errors

# E11: unsupported RINEX version
mkdir -p E11 && sed '1s/3\.04/9.99/' ../$SRC.rnx > E11/$N.rnx

# E12: END OF HEADER line removed
mkdir -p E12 && grep -v "END OF HEADER" ../$SRC.rnx > E12/$N.rnx

# E13: same station and day present twice
mkdir -p E13 && cp ../$SRC.rnx E13/$N.rnx && cp ../$SRC.rnx E13/${N}_copy.rnx

# E14: approximate position set to zero
mkdir -p E14 && awk '/APPROX POSITION XYZ/{printf "%14.4f%14.4f%14.4f%18s%-20s\n",0,0,0,"","APPROX POSITION XYZ"; next} {print}' ../$SRC.rnx > E14/$N.rnx

# E15: unknown antenna type
mkdir -p E15 && awk '/ANT # \/ TYPE/{printf "%-20s%-20s%20s%-20s\n","1","UNKNOWN NONE","","ANT # / TYPE"; next} {print}' ../$SRC.rnx > E15/$N.rnx

# E16: Windows line endings
mkdir -p E16 && awk '{printf "%s\r\n",$0}' ../$SRC.rnx > E16/$N.rnx

# E17: only the first 12 hours of data
mkdir -p E17 && awk '/END OF HEADER/{h=1} h && $1==">" && $5>=12{exit} {print}' ../$SRC.rnx > E17/$N.rnx

# E18: header only, no epochs
mkdir -p E18 && awk '{print} /END OF HEADER/{exit}' ../$SRC.rnx > E18/$N.rnx

# E19: truncated orbit product
mkdir -p E19 && head -c 300000 $P/COD0OPSFIN_20260600000_01D_05M_ORB.SP3.gz > E19/COD0OPSFIN_20260600000_01D_05M_ORB.SP3.gz

# E20: ERP missing (other products present)
mkdir -p E20 && cp $P/COD0OPSFIN_20260600000_01D_05M_ORB.SP3.gz $P/COD0OPSFIN_20260600000_01D_30S_CLK.CLK.gz $P/COD0OPSFIN_20260600000_01D_01D_OSB.BIA.gz E20/

cat >> GROUND_TRUTH.csv <<'CSV'
E11,RINEX version set to 9.99,unsupported RINEX version,blocking
E12,END OF HEADER removed,header incomplete,blocking
E13,same station and day twice,duplicate file,warning
E14,APPROX POSITION XYZ set to 0,station position missing,warning
E15,antenna type set to UNKNOWN,antenna not known,warning
E16,CRLF line endings,unexpected line endings,warning
E17,only first 12 h kept,coverage shorter than 24 h,warning
E18,header only,no observation epochs,blocking
E19,SP3.gz truncated,product file corrupt,blocking
E20,ERP file not provided,required product missing,blocking
CSV
echo "Done E11-E20"
