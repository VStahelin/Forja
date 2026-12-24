"""Edição local de Misty Mountains. Argumentos: MP3 enviado, pasta dos OGG Grave contínuo e pasta de saída."""
import sys,json
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter,sosfiltfilt,fftconvolve,resample_poly
from scipy.ndimage import gaussian_filter1d
from musica.render import lufs,pico_real,reverbero
from musica.editar import gravar
from musica.conferir import conferir
src,stems,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True,parents=True)
name='misty_mountains_nevoa'
rate=44100
def read(p):
    x,r=sf.read(p,always_2d=True)
    if r!=rate: x=resample_poly(x,rate,r,axis=0)
    return x
def band(x,a,b,order=3):
    return sosfiltfilt(butter(order,[a,b],fs=rate,btype='band',output='sos'),x,axis=0)
def rms(x):return np.sqrt(np.mean(x*x))
def soften(x):
    # Comprimir ataques em escalas de 35 ms e 360 ms, preservando o arco de cada frase.
    k=441
    a=np.mean(x[:len(x)//k*k].reshape(-1,k*2)**2,axis=1)
    fast=np.sqrt(gaussian_filter1d(a,3.5))
    slow=np.sqrt(gaussian_filter1d(a,36))
    ref=np.percentile(slow,65)
    g=np.clip(((slow+.06*ref)/(fast+.06*ref))**.72*(ref/(slow+.19*ref))**.42,.35,2.0)
    return x*np.interp(np.arange(len(x))/k,np.arange(len(a)),g)[:,None]
raw=read(src)
n=len(raw)
t=np.arange(n)/rate
# Preservar apenas a faixa grave do canto, descartando palavras e sons da cena.
base=band(raw,63,183,8)
base=base.mean(axis=1,keepdims=True)*.87+base*.13
arco=read(stems/'misty_mountains_grave__arco.ogg')[:n]
baixo=read(stems/'misty_mountains_grave__grave.ogg')[:n]
arco=band(arco,78,760)+.16*band(arco,760,1750)
baixo=band(baixo,48,310)
ir=band(reverbero('catedral',1),65,930)
def room(x,wet):
    x=soften(x)
    tail=fftconvolve(x,ir,axes=0)[:n]
    return x/rms(x)+wet*tail/rms(tail)
layers={'cordas':room(arco,.69),'baixo':room(baixo,.48)*.41,'ressonancia':room(base,.54)*1.26}
# Abertura escura, depois mais presença do arco. A última frase decai lentamente.
layers['cordas']*=np.interp(t,[0,16,22,50,59,84,92],[.57,.7,.94,.89,1,1.08,.8])[:,None]
fade=np.sin(np.clip(t/2,0,1)*np.pi/2)**2*np.sin(np.clip((n/rate-t)/2.4,0,1)*np.pi/2)**2
for y in layers.values(): y*=fade[:,None]
mix=sum(layers.values())
for _ in range(2):
    # O mesmo ganho para as três pistas mantém a soma fiel à mixagem.
    env=np.mean(mix[:n//441*441].reshape(-1,882)**2,axis=1)
    a=np.sqrt(gaussian_filter1d(env,1.9))
    b=np.sqrt(gaussian_filter1d(env,27))
    curve=np.clip(((b+.07)/(a+.07))**.76,.52,1.65)
    ride=np.interp(np.arange(n)/441,np.arange(len(curve)),curve)[:,None]
    for layer in layers.values(): layer*=ride
    mix=sum(layers.values())
gain=min(10**((-18-lufs(mix))/20),.81/pico_real(mix))
mix*=gain
files=[]
for suffix,x in [('',mix)]+[('__'+k,v*gain) for k,v in layers.items()]:
    p=out/(name+suffix+'.ogg')
    gravar(p,x)
    files.append(conferir(p,n/rate,None if suffix else -18,False,camada=bool(suffix)))
    print(files[-1])
sf.write(out/'nevoa.wav',mix,rate,'PCM_24')
info=dict(titulo='Misty Mountains | Névoa',tipo='musica',tags=['cover','teste','tensão suave','grave contínuo','cordas'],camadas=list(layers),instrumentos=['violoncelos','contrabaixo','ressonância grave filtrada'],origem='edicao',segundos=round(n/rate,3),loop=False,licenca='Cover para teste interno. Gravação fornecida pelo usuário e instrumentos Versilian CC0-1.0.',pode_vender=False,conferencia=files,avisos=[])
(out/(name+'.json')).write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
for x in [mix]:
    v=10*np.log10(np.mean(x[rate:91*rate].reshape(-1,4410,2)**2,axis=(1,2)))
    print('grave %',100*(rms(band(x,55,175))/rms(x))**2,'variacao',np.percentile(abs(np.diff(v)),95))
