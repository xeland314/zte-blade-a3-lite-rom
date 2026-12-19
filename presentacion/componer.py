# Exporta rom_zte.md con slides.c, añade logo y fotos, y crea el PDF
import subprocess as sp,glob,re,os
from PIL import Image,ImageDraw,ImageFont,ImageChops
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('png',exist_ok=True)
for f in glob.glob('png/*.png'): os.remove(f)
sp.run(['slides','-s','1.7','-f','Liberation Sans','-e','png','-er','1920x1080','../rom_zte.md'],cwd='png',check=True)
# Fotos por título de diapositiva: (archivo, pie). 'abajo' las pone en fila bajo el texto
F={'Extraer y flashear una ROM':[('gato.jpg','Logo personalizado')],
 'El proyecto':['abajo',('zte.jpg','Antes'),('placa2.jpg','Reparación'),('gato.jpg','Después')],
 'Estado inicial':[('zte.jpg','Logo original'),('ver.jpg','Versión del sistema')],
 'El problema':[('puntas.jpg','Puntas en los contactos'),('multi.jpg','Multímetro')],
 'Desarme y limpieza':['abajo',('placa1.jpg','Placa dentro del teléfono'),('placa2.jpg','Placa retirada'),('spray.jpg','Limpiaplacas')],
 'Reparación':[('cautin.jpg','Cautín'),('sold.jpg','Cables en la placa')],
 'Prueba de los cables':[('cables.jpg','Cables de los botones')],
 'Modo download':[('down1.jpg','Pantalla negra'),('down2.jpg','Linterna encendida')],
 'Descargar la ROM':[('descarga.jpg','Página de descarga')],
 'Respuesta del teléfono':[('term.png','Captura de la extracción')],
 'Cambiar el logo':[('logo_zte.png','Original'),('logo.png','Nuevo')],
 'Borrado de fábrica':[('borr.jpg','El recovery borra los datos'),('gato.jpg','El teléfono reinicia')],
 'Primer arranque':[('hola.jpg','Bienvenida'),('copia.jpg','Configuración inicial')],
 'Resultado':[('home.jpg','Pantalla de inicio'),('apps.jpg','Apps de fábrica')],
 'Conclusiones':[('gato.jpg','Resultado final')]}
T=re.findall(r'^---\n# (.+)$',open('rom_zte.md').read(),re.M)
assert set(F)<=set(T),set(F)-set(T)
letra=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',28)
fs=sorted(glob.glob('png/*.png'),key=lambda x:int(re.findall(r'\d+',os.path.basename(x))[-1])); out=[]
assert len(fs)==len(T),(len(fs),len(T))
def red(im,r,borde=True):
    k=3; m=Image.new('L',(im.width*k,im.height*k)); ImageDraw.Draw(m).rounded_rectangle((0,0,m.width-1,m.height-1),r*k,fill=255)
    if borde:
        o=Image.new('RGBA',m.size); ImageDraw.Draw(o).rounded_rectangle((0,0,m.width-1,m.height-1),r*k,outline='#0048b6',width=5*k)
        im.paste(o.resize(im.size,1),(0,0),o.resize(im.size,1))
    return im,m.resize(im.size,1)
for n,f in enumerate(fs,1):
    im=Image.open(f).convert('RGB'); L=Image.open('logo_iet.png').convert('RGB').resize((350,105),1); L,m=red(L,12,False); im.paste(L,(1500,48),m)
    ph=list(F.get(T[n-1],[])); ab='abajo' in ph; ph=[p for p in ph if p!='abajo']
    h,y=(360,650) if ab else (630,300)
    qs=[]
    for p,pie in ph:
        q=Image.open(p).convert('RGB'); w=round(q.width*h/q.height); k=min(1,880/w); qs.append((q.resize((round(w*k),round(h*k)),1),pie))
    s=36; tot=sum(q.width for q,_ in qs)+s*(len(qs)-1); x=(1920-tot)//2 if ab else 1850-tot
    if qs:
        zona=im.crop((x-15,y-10,x+tot+10,y+qs[0][0].height+50)); dif=ImageChops.difference(zona,Image.new('RGB',zona.size,'white')).convert('L').point(lambda v:255*(v>40))
        if dif.getbbox(): print('AVISO: la imagen tapa texto en',n,T[n-1],dif.getbbox())
    d=ImageDraw.Draw(im)
    for q,pie in qs:
        w=q.width; q,m=red(q,24); im.paste(q,(x,y),m); d.text((x+w/2,y+q.height+12),pie,font=letra,fill='#4a5a78',anchor='ma'); x+=w+s
    im.save(f); out.append(im)
out[0].save('Presentacion_ROM_ZTE.pdf',save_all=True,append_images=out[1:],resolution=144,quality=92,title='Extraer y flashear una ROM',author='Christopher Alexander Villamarín Pila')
print(len(out),'diapositivas')
