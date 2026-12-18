BEGIN { FS="\t"; OFS="\t" }
{
  total++
  if (NF != 61) bad++
  if ($2 == filedate) { daytotal++; daygeo[$54]++ }
  hk=0
  if ($54=="HK" || $38=="HK" || $46=="HK" || $8=="HKG" || $18=="HKG") hk=1
  else {
    s=tolower($7 " " $17 " " $37 " " $45 " " $53)
    if (index(s,"hong kong")>0 || index(s,"hongkong")>0) hk=1
  }
  if (hk) { print $1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13,$14,$15,$16,$17,$18,$19,$20,$21,$22,$23,$24,$25,$26,$27,$28,$29,$30,$31,$32,$33,$34,$35,$36,$37,$38,$39,$41,$42,$43,$44,$45,$46,$47,$49,$50,$51,$52,$53,$54,$55,$57,$58,$59,filedate,$61; hkc++ }
}
END {
  printf("%s\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\n", filedate, total, hkc, bad, daytotal, daygeo["HK"], daygeo["SN"], daygeo["TW"], daygeo["MC"], daygeo["CH"], daygeo["US"], daygeo["UK"], zipsize, md5ok) > statfile
}
