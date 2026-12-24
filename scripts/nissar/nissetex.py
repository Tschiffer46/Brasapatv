# Hats, brims with names, sweaters and sleeves for the ten small gnomes (from the shared yarn code).
s0=open('tomtetex.py').read(); s0=s0[:s0.index("names=[n.strip() for n in open('tomtar.txt')")]; exec(s0.replace('w*.315','w*.335').replace('h*.80*big','h*.84*big').replace('int(3*big)','int(4.5*big)').replace("f'tex/{n}","f'nt/{n}"))
names=[n.strip() for n in open('nissar.txt') if n.strip()]; PINE,NAVY,ORA=lin('1d5c50'),lin('2f4562'),lin('b4521c')
# hat: colours + bands, brim: base + ink, body: colours + bands. The four that were there before keep their looks.
L=[(([CRM,RED,GRN],[(None,0,2),(ch(TREE),1,2),(THIN,2,2)]),(GRN,CRM),([RED,CRM],[(None,0,2),(ch(HEART),1,4)])),
   (([BUR,CRM,GLD],[(None,0,4),(DOT,1,3)]),(CRM,BUR),([GRN,CRM,RED],[(None,0,2),(ch(DEER),1,3),(THIN,2,2)])),
   (([TEAL,CRM,RED],[(BAR,1,5),(BAR,2,5)]),(RED,CRM),([SLATE,CRM,RED],[(None,0,3),(ch(SNOW),1,2),(THIN,2,2)])),
   (([GRN,CRM,RED],[(None,0,3),(ch(HEART),1,3),(CHK,2,3)]),(CRM,GRN),([RED,CRM],[(None,0,2),(LICE,1,2)])),
   (([PINE,GLD,CRM],[(None,0,3),(ch(STAR),1,2),(THIN,2,3)]),(CRM,PINE),([MUS,CRM,RED],[(None,0,3),(ZIG,1,2),(THIN,2,3)])),
   (([RED,CRM],[(BAR,1,5)]),(GRN,CRM),([NAVY,CRM],[(None,0,2),(LICE,1,2)])),
   (([BUR,CRM],[(None,0,3),(ch(SNOW),1,3),(THIN,1,2),(ZIG,1,3)]),(CRM,BUR),([TEAL,CRM],[(None,0,3),(ch(HEART),1,3)])),
   (([RED,CRM],[(None,0,3),(ch(SNOW),1,3),(THIN,1,2),(ZIG,1,2),(THIN,1,3)]),(CRM,RED),([GRN,CRM],[(None,0,6),(ZIG,1,3)])),
   (([NAVY,CRM,RED],[(None,0,3),(ch(DEER),1,2),(THIN,2,2),(ZIG,1,2)]),(CRM,NAVY),([RED,CRM,GRN],[(None,0,3),(CHK,1,3),(THIN,2,2)])),
   (([MUS,RED,CRM],[(None,0,3),(ZIG,1,2),(THIN,2,2),(ch(HEART),1,3)]),(RED,CRM),([PINE,CRM],[(None,0,3),(ch(STAR),1,3)]))]
for i,n in enumerate(names):
    (p,s),br,(q,u)=L[i]; save(f'hat{i}',*yarn(bands(60,56,s),p,500+i)); name(n,*br,520+i,f'brim{i}'); save(f'body{i}',*yarn(bands(34,64,u),q,540+i)); save(f'slv{i}',*yarn(np.zeros((20,24),int),[q[0]],560+i))
import shutil; [shutil.copy(f'tex/{f}',f'nt/{f}') for f in ('sock.png','sockh.png','cane.png')]
g=np.vstack([np.hstack([cv2.resize(cv2.imread(f'nt/brim{i}.png'),(576,113),interpolation=cv2.INTER_AREA) for i in (a,a+1)]) for a in range(0,10,2)]); cv2.imwrite('nt_brims.png',g)
