"""RailProof common component database. mm from lower left."""
from pathlib import Path
from math import *
import csv,json,sys,os,random
A=Path(__file__).resolve().parent
BASE=A.parent
W,H=81.28,40.64
O='1V2_ROOT';G='GND';V='VIN12';I='INTVCC';S='SW'
PINS='RT PHMODE MODE FB TRACK/SS ITH RUN PGOOD VON PGND SW SW SW SW SW SW PVIN PVIN SVIN BOOST INTVCC SGND CLKOUT CLKIN EP'.split()
nets=['RT',G,I,'FB','SS','ITH',V,'PGOOD',O,G]+[S]*6+[V,V,'SVIN','BOOST',I,G,'CLKOUT',G,G]
revs=['R5']
def csvout(p,rows):
 rows=list(rows)
 with open(p,'w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,rows[0].keys());w.writeheader();w.writerows(rows)
def uid(s):
 return ''.join(random.Random(s+str(i)).choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for i in range(8))
def pair(p,w,h):return [(-p/2,0,w,h),(p/2,0,w,h)]
geo={'0603':(1.6,.8,.9,pair(1.6,.85,.9)),'0805':(2,1.25,1.4,pair(2,1,1.4)),'1206':(3.2,1.6,1.9,pair(3,1.3,1.8)),
 '1210':(3.2,2.5,2.7,pair(3.1,1.4,2.8)),'T520A':(3.2,1.6,1.8,pair(2.6,1.4,1.8)),
 'SOD323':(2.7,1.4,1.1,pair(2.35,.9,1.05)),'IHLP2525':(6.86,6.47,3,pair(5.84,2.42,3.5)),
 'POWER':(9,3,0,pair(6,3,3)),'PROBE':(3.84,1.3,0,pair(2.54,1.3,1.3)),'TP':(1.3,1.3,0,[(0,0,1.3,1.3)])}
geo['UF24']=(4,4,.8,[(-1.9,1.25-i*.5,.7,.25) for i in range(6)]+[(-1.25+i*.5,-1.9,.25,.7) for i in range(6)]+[(1.9,-1.25+i*.5,.7,.25) for i in range(6)]+[(1.25-i*.5,1.9,.25,.7) for i in range(6)]+[(0,0,2.45,2.45)])
parts={}
def add(ref,val,mpn,pkg,rating,ns,x,y,ang=0):
 w,h,z,ps=geo[pkg]; pads=[]
 for i,(u,v,dx,dy) in enumerate(ps):
  for _ in range(ang//90):u,v,dx,dy=-v,u,dy,dx
  pads.append([str(i+1),ns[i],round(x+u,4),round(y+v,4),dx,dy])
 if ang%180:w,h=h,w
 link={'U':'https://www.analog.com/en/products/ltc3605a.html','L':'https://www.vishay.com/docs/34104/ihlp-2525cz-01.pdf'}.get(ref[0],'https://www.digikey.com/en/products/result?keywords='+mpn.replace(' ','%20'))
 if pkg=='T520A':link='https://search.kemet.com/download/specsheet/T520A107M006ATE025'
 if not z:link='Custom copper feature'
 parts[ref]=dict(ref=ref,val=val,mpn=mpn,pkg=pkg,rating=rating,ns=ns,x=x,y=y,rot=ang,w=w,h=h,z=z,pads=pads,uid=uid('RP'+ref),url=link)
add('U1','LTC3605A','LTC3605AEUF#PBF','UF24','20 V / 5 A class',nets,15,20)
add('L1','680nH','IHLP2525CZERR68M01','IHLP2525','20% 5.5mR max 15.5A heat 25A sat',[S,O],22,18.4)
add('D1','Schottky','CMDSH2-3F TR','SOD323','30V 200mA SOD-323F, 1=K',['BOOST',I],15.1,26.65,180)
for j,(v,m,n,x,y,r) in enumerate([
 ('10R','10R',[V,'SVIN'],18.1,23.2,180),('162k','162K',['RT',G],10.7,22.2,180),('12k','12K',['ITH','COMP'],10.4,17.2,180),('4k99','4K99',[O,'FB'],7.8,20.3,0),('4k99','4K99',['FB',G],10.4,20.3,0),('100k','100K',[I,'PGOOD'],11.5,12,0)]):
 add('R'+str(j+1),v,'RC0603FR-07'+m+'L','0603','1% 0.1W',n,x,y,r)
caps=[
 ('22u','GRM32ER61E226KE15L','1210','25V 10% X5R',[V,G],20.96,27.95,90),
 ('22u','GRM32ER61E226KE15L','1210','25V 10% X5R',[V,G],24.35,27.95,90),
 ('100n','GRM188R71H104KA93D','0603','50V 10% X7R',['SVIN',G],18.1,24.9,0),
 ('100n','GRM188R71H104KA93D','0603','50V 10% X7R',['BOOST',S],16.25,24.45,270),
 ('2u2','GRM21BR71A225KA01L','0805','10V 10% X7R',[I,G],13.5,23.75,180),
 ('1n','GRM1885C1H102JA01D','0603','50V 5% C0G',['SS',G],10.4,18.7,180),
 ('330p','GRM1885C1H331JA01D','0603','50V 5% C0G',['COMP',G],7.55,17.2,180),
 ('10p','GRM1885C1H100JA01D','0603','50V 5% C0G',['ITH',G],10.4,15.55,180),
 ('47p','GRM1885C1H470JA01D','0603','50V 5% C0G',[O,'FB'],7.8,21.85,0),
 ('47u','GRM31CR60J476ME19L','1206','6.3V 20% X5R',[O,G],27.65,16.0,270),
 ('47u','GRM31CR60J476ME19L','1206','6.3V 20% X5R',[O,G],27.65,21.2,90),
 ('10u','GRM21BR61C106KE15L','0805','16V 10% X5R',[O,G],66,13.05,270),
 ('10u','GRM21BR61C106KE15L','0805','16V 10% X5R',[O,G],66,26.85,90),
 ('100u POL','T520A107M006ATE025','T520A','6.3V 20% ESR 25mR + pad 1',[O,G],69,28.65,90)]
for j,row in enumerate(caps):add('C'+str(j+1),*row)
add('C15','100u POL','T520A107M006ATE025','T520A','6.3V 20% ESR 25mR + pad 1',[O,G],69,11.65,270)
for j,x in enumerate([20.15,21.65,23.15,24.65],16):
 add('C'+str(j),'100n','GRM188R71H104KA93D','0603','50V 10% X7R',[V,G],x,23.35,90)
for ref in ['R4','R5']:
 parts[ref].update(mpn='RG1608N-4991-W-T1',rating='0.05% 0.1W 10ppm/K',url='https://www.digikey.com/en/products/detail/susumu/RG1608N-4991-W-T1/602049')
add('J1','12V IN','RP-CU-3X3-P6','POWER','Solder wire + / return',[V,G],6,30,270)
for r,y in [('J2',16),('J3',24)]:add(r,'LOAD '+('A' if r=='J2' else 'B'),'RP-CU-3X3-P6','POWER','3x3 mm bare copper + / return',[O,G],72,y)
for r,x,y,ang in [('TP1',30,28,90),('TP2',72.7,11.3,270),('TP3',72.7,28.7,90)]:add(r,'V / G','RP-CU-KELVIN-P254','PROBE','1.3 mm + / return',[O,G],x,y,ang)
add('TP4','PGOOD','RP-CU-13','TP','Open drain monitor',['PGOOD'],14.5,12)
add('TP5','CLKOUT','RP-CU-13','TP','Clock monitor',['CLKOUT'],11,25.6)
def setup(rev):
 p=parts['C12'];add('C12',p['val'],p['mpn'],'0805',p['rating'],[O,G],*( (30,11) if rev=='R0' else (66,13.05) ),270)
 for p in parts.values():p['dnp']=p['ref']=='C14' and rev not in ('R4','R5')
def pad(r,n=1):return tuple(parts[r]['pads'][n-1][2:4])
holes=[(x,y) for x in (3.5,77.78) for y in (3.5,37.14)]
if __name__=='__main__':print(len(parts),sum(len(x['pads']) for x in parts.values()))

