# Exporta rom_zte.md con slides.c, añade logo y fotos, y crea el PDF
import subprocess as sp,glob,re,os
from PIL import Image,ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('png',exist_ok=True)
for f in glob.glob('png/*.png'): os.remove(f)
sp.run(['slides','-s','1.7','-f','Liberation Sans','-e','png','-er','1920x1080','../rom_zte.md'],cwd='png',check=True)
F={1:['gato.jpg'],3:['multi.jpg'],4:['sold.jpg'],5:['down1.jpg'],10:['logo.png'],12:['borr.jpg'],13:['gato.jpg','hola.jpg','home.jpg']}
fs=sorted(glob.glob('png/*.png'),key=lambda x:int(re.findall(r'\d+',os.path.basename(x))[-1])); out=[]
def red(im,r,borde=True):
    k=3; m=Image.new('L',(im.width*k,im.height*k)); ImageDraw.Draw(m).rounded_rectangle((0,0,m.width-1,m.height-1),r*k,fill=255)
    if borde:
        o=Image.new('RGBA',m.size); ImageDraw.Draw(o).rounded_rectangle((0,0,m.width-1,m.height-1),r*k,outline='#0048b6',width=5*k)
        im.paste(o.resize(im.size,1),(0,0),o.resize(im.size,1))
    return im,m.resize(im.size,1)
for n,f in enumerate(fs,1):
    im=Image.open(f).convert('RGB'); L=Image.open('logo_iet.png').convert('RGB').resize((350,105),1); L,m=red(L,12,False); im.paste(L,(1500,48),m)
    ph=F.get(n,[]); h=680 if len(ph)<2 else 560; x=1850
    for p in reversed(ph):
        q=Image.open(p).convert('RGB'); q=q.resize((round(q.width*h/q.height),h),1); x-=q.width; y=300 if len(ph)<2 else 370
        q,m=red(q,24); im.paste(q,(x,y),m); x-=28
    im.save(f); out.append(im)
out[0].save('Presentacion_ROM_ZTE.pdf',save_all=True,append_images=out[1:],resolution=144,quality=92,title='Extraer y flashear una ROM',author='Christopher Alexander Villamarín Pila')
print(len(out),'diapositivas')
