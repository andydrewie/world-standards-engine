from read import *
def ck(k,*terms):
 z=extract(k).replace('\f',' ')
 absent=[s for s in terms if s.casefold() not in z.casefold()]
 if absent: print('MISS',k,absent)
 else: good.add(k)
 return z

good=set()
for i,n in [('UP-037',0),('UP-044',2),('UP-045',2),('UP-002',0),('UP-007',0),('UP-017',0),('UP-038',0),('UP-059',0),('UP-080',24)]:
 a=extract(i)
 cnt=len(re.findall(r'(?<![A-Za-z0-9])H20(?![A-Za-z0-9])',a))
 assert cnt==n
 good.add(i)
 print(i,'H20',cnt)
ck('UP-001','GDDR6','Turing','Quadro')
ck('UP-013','TSMC 4N','HBM3','H100')
ck('UP-101','performance evaluation','HBM3','H100','third quarter')
ck('UP-036','141GB','HBM3e','H200')
ck('UP-046','24GB 8H HBM3E','H200','second calendar quarter')
ck('UP-047','HBM3E','36GB')
ck('UP-048','4NP TSMC')
ck('UP-067','Foxconn in Houston','Wistron in Dallas','Amkor and SPIL')
ck('DN-030','Foxconn in Houston','Wistron in Dallas','Amkor and SPIL')
ck('DN-036','Fort Worth','Wistron','GB300','Vera Rubin')
ck('UP-076','HBM3E and HBM4','Samsung','more than 50,000')
ck('UP-077','HBM4','NVIDIA','more than 50,000')
ck('UP-086','HBM4','mass production','designed for the NVIDIA Vera Rubin platform')
ck('UP-092','memory','SK hynix')
ck('UP-093','memory','NVIDIA')
ck('UP-094','SK Telecom','SK hynix HBM4','2027')
ck('DN-022','ESC N8-E11','HGX H100')
ck('DN-026','GB200','Wiwynn')
ck('DN-027','GB200','LITEON')
ck('DN-035','Vera','Rubin')
ck('DN-037','GB300','W775-V10')
ck('DN-039','GIGABYTE','subsidiary','Vera')
ck('DN-040','Quanta Computer','parent')
ck('DN-041','QCT','subsidiaries')
ck('DN-059','Anlatan','will be among','HGX','PCIe')
ck('DN-107','Anlatan','is using H100','CoreWeave')
ck('DN-063','privately owned','DGX')
ck('DN-064','GB200','NVL72')
ck('DN-065','CoreWeave','Blackwell')
for i,trigger in [('DN-103','Borrowing'),('DN-104','Borrowing'),('DN-105','Withdrawal')]:
 ck(i,'sixty (60) days after the date of each '+trigger,'applicable racks','commercially reasonable efforts to deliver copies','to the Administrative Agent')
for i,p in [('DN-091','225'),('DN-093','395'),('DN-094','485')]:
 ck(i,p,'590','CoreWeave')
ck('DN-003','Customer A, represented 13%','approximately 19%')
ck('DN-004','Direct Customer B 11 % 13 %','23,684')
ck('DN-008','44,209','19,173','15,687','8,291','3,445','90,805','99 %')
ck('DN-009','39,177','97,759','13,751','30,301','2,973','16,617','1,105','3,134','86 %')
ck('DN-010','77,482','76 %')
ck('DN-012','91 %','non-top-five customer','restricted parent company','14 %, 11 %, and 11 %')
ck('DN-014','25,685','44,062')
ck('DN-015','32,897','58,582','16,550','13,644','2,029','46,743')
bill=[44209,15687,8291,19173+3445]
hq=[97759-39177,30301-13751,16617-2973,3134-1105]
assert hq==[58582,16550,13644,2029]
assert sum(hq)==sum(bill)==90805
assert hq[0]==25685+32897
print('FY26 H1 billing, HQ, positive change',bill,hq,sum(max(0,h-b) for h,b in zip(hq,bill)))
for i,s in [(3,'1.32 billion'),(4,'1.22 billion'),(5,'287 million'),(6,'400 million'),(7,'702 million'),(8,'17 %'),(18,'5.5 billion'),(19,'4,538'),(21,'(180) 4,538 4,358'),(22,'6.3 billion'),(23,'100 billion'),(26,'22,935,780'),(28,'$30B from NVIDIA'),(29,'$122 billion'),(37,'not generated any revenue'),(54,'90 days up to one year'),(55,'$0.4 billion'),(56,'4,583'),(57,'$ 518'),(58,'did not result in a misstatement'),(59,'Taiwan deliveries of controlled products involving one customer'),(60,'105.0 Power and systems credit support guarantees 9.5 Total $ 118.0')]:
 ck(f'FN-{i:03d}',s)
assert 4538-180==4358
assert 22935780 * 8720 == 200000001600
a=ck('FN-039','1,015,000,000','980,000,000','262,500,000')
a=a[a.index('1,015,000,000'):]
values=[int(x.replace(',','')) for x in re.findall(r'\b\d{1,3}(?:,\d{3}){2,3}\b',a[:870])][:42]
assert len(values)==42
table=[values[n:n+7] for n in range(0,42,7)]
assert [sum(r) for r in table]==[7250000000,7000000000,7000000000,1875000000,1875000000,25000000000]
assert list(map(sum,zip(*table[:-1])))==table[-1]
print('underwriting row sums',list(map(sum,table)))
a=ck('FN-057','Neocloud agreements (1) $ — $ 6 $ 7 $ 6 $ 5 $ 8 $ 32','Supply and capacity $ 69 $ 203 $ 92 $ 10 $ 8 $ 8 $ 390','2 7 7 6 4 2 28','1 2 4 4 63 74','5 11 2 2 — — 20','6 — — — — — 6')
assert 390+28+74+20+6==518
assert 35+1050+95==1180
for i,terms in [(4,['0.66','0.50','exaflop']),(5,['eight H100','1,312']),(6,['eight NVIDIA Blackwell B200','2,274']),(10,['1,857,415','2,074,450']),(11,['1,755,390','2,074,450']),(12,['1,755,666']),(13,['2,975,189']),(15,['limited assurance'])]:
 ck(f'EN-{i:03d}',*terms)
assert 1857415-1755390==102025
print('eligible anchors',len(good),len({byid[k]['sha256'] for k in good}))
print(' '.join(sorted(good)))
