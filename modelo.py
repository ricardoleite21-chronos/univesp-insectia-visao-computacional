"""Classificador didático de desenhos sintéticos. Não identifica espécies."""
from functools import lru_cache
from io import BytesIO
from math import fsum
from random import Random
from PIL import Image, ImageDraw, ImageOps, UnidentifiedImageError

CLASSES=("Borboleta","Gafanhoto","Joaninha","Libélula","Mosquito")
LIMITE_BYTES=2*1024*1024
Image.MAX_IMAGE_PIXELS=6_250_000

# Matrizes de traços autorais; não derivadas de fotos ou do código acadêmico.
TRACOS={
"Borboleta":[(18,19,60,66),(68,19,110,66),(26,57,60,91),(68,57,102,91),(59,34,69,100)],
"Gafanhoto":[(24,56,92,72),(83,46,106,65),(12,64,66,72)],
"Joaninha":[(32,33,96,103),(50,19,77,48)],
"Libélula":[(13,33,60,57),(68,33,115,57),(20,55,60,71),(68,55,108,71),(60,20,68,106)],
"Mosquito":[(56,34,72,91),(38,40,60,66),(68,40,90,66),(59,23,69,39)],
}
LINHAS={
"Gafanhoto":[((42,67),(28,92),(5,94)),((52,65),(83,88),(95,98)),((98,49),(115,29))],
"Mosquito":[((61,61),(30,83),(20,101)),((67,61),(98,83),(108,101)),((58,63),(28,52),(11,57)),((68,63),(100,52),(117,57))],
"Borboleta":[((62,36),(43,15)),((66,36),(85,15))],
}


def ilustração(classe, semente):
    rng=Random(semente)
    im=Image.new("L",(128,128),rng.randint(225,255))
    draw=ImageDraw.Draw(im)
    tinta=rng.randint(0,38)
    for box in TRACOS[classe]:
        draw.ellipse(tuple(v+rng.randint(-3,3) for v in box),fill=tinta)
    for line in LINHAS.get(classe,[]):
        draw.line(line,fill=tinta,width=rng.randint(2,5))
    branco=rng.randint(225,255)
    return im.rotate(rng.uniform(-14,14), resample=Image.Resampling.BILINEAR,
                     expand=False,fillcolor=branco)


def vetor(im):
    if im.mode in ("RGBA","LA") or "transparency" in im.info:
        rgba=im.convert("RGBA")
        im=Image.alpha_composite(Image.new("RGBA",rgba.size,"white"),rgba)
    gray=im.convert("L")
    gray.thumbnail((512,512))
    lo,hi=gray.getextrema()
    if hi-lo < 66:
        return None
    binary=gray.point(lambda p:255 if p < (lo+hi)/2 else 0)
    box=binary.getbbox()
    if not box or box[2]-box[0]<10 or box[3]-box[1]<10:
        return None
    if sum(binary.histogram()[1:]) / (gray.width*gray.height) > .92:
        return None
    crop=binary.crop(box)
    crop.thumbnail((24,24),Image.Resampling.LANCZOS)
    canvas=Image.new("L",(24,24),0)
    canvas.paste(crop,((24-crop.width)//2,(24-crop.height)//2))
    return tuple(x/255 for x in canvas.tobytes())


@lru_cache(maxsize=1)
def exemplos():
    return tuple((classe,vetor(ilustração(classe,1000+i))) for classe in CLASSES for i in range(28))


def classificar(im):
    v=vetor(im)
    if v is None:
        return {"classe":None,"motivo":"imagem sem forma ou contraste suficiente"}
    dist={}
    for c,w in exemplos():
        erro=fsum((a-b)**2 for a,b in zip(v,w))/len(v)
        dist[c]=min(dist.get(c,1),erro)
    ordem=sorted(dist,key=dist.get)
    melhor,seguinte=ordem[:2]
    erro=dist[melhor]
    margem=dist[seguinte]-erro
    if erro>.14 or margem<.018:
        return {"classe":None,"motivo":"fora do padrão didático ou resultado ambíguo"}
    return {"classe":melhor,"distancia":round(erro,4),"margem":round(margem,4)}


def abrir(raw):
    if not 0<len(raw)<=LIMITE_BYTES:
        raise ValueError("O arquivo precisa ter até 2 MiB e não pode estar vazio.")
    try:
        with Image.open(BytesIO(raw),formats=["PNG","JPEG"]) as im:
            if getattr(im,"n_frames",1)!=1 or min(im.size)<24 or max(im.size)>2500:
                raise ValueError("Use uma imagem estática com lados entre 24 e 2.500 px.")
            im.load()
            return ImageOps.exif_transpose(im)
    except (UnidentifiedImageError,OSError,Image.DecompressionBombError) as exc:
        raise ValueError("Formato inválido. Use PNG ou JPEG íntegro.") from exc


def avaliar():
    resultado={c:{s:0 for s in (*CLASSES,"Abstenção")} for c in CLASSES}
    for c in CLASSES:
        for n in range(3000,3030):
            p=classificar(ilustração(c,n))["classe"]
            resultado[c][p or "Abstenção"]+=1
    return resultado
