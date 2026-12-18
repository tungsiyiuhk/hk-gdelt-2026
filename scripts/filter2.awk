BEGIN { FS="\t"; OFS="\t" }
{
  total++
  if (NF != 58) bad++
  if ($2 == filedate) {
    daytotal++
    daygeo[$52]++
  }
  hk=0
  if ($52=="HK" || $38=="HK" || $45=="HK" || $8=="HKG" || $18=="HKG") hk=1
  else {
    s=tolower($7 " " $17 " " $37 " " $44 " " $51)
    if (index(s,"hong kong")>0 || index(s,"hongkong")>0) hk=1
  }
  if (hk) { print $0; hkc++ }
}
END {
  printf("%s\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\n", filedate, total, hkc, bad, daytotal, daygeo["HK"], daygeo["SN"], daygeo["TW"], daygeo["MC"], daygeo["CH"], daygeo["US"], daygeo["UK"], zipsize, md5ok) > statfile
}
