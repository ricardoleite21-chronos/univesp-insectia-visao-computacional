"""Classificador didático de desenhos sintéticos. Não identifica espécies."""
from functools import lru_cache
from math import fsum
import os
from random import Random
from struct import unpack
from zlib import crc32

# Limites também no decodificador, antes de importar OpenCV.
os.environ["OPENCV_IO_MAX_IMAGE_WIDTH"] = "2500"
os.environ["OPENCV_IO_MAX_IMAGE_HEIGHT"] = "2500"
os.environ["OPENCV_IO_MAX_IMAGE_PIXELS"] = "6250000"
import cv2
import numpy as np

CLASSES = ("Borboleta", "Gafanhoto", "Joaninha", "Libélula", "Mosquito")
LIMITE_BYTES = 2 * 1024 * 1024
PNG = b"\x89PNG\r\n\x1a\n"
TRACOS = {
    "Borboleta": [(18,19,60,66),(68,19,110,66),(26,57,60,91),(68,57,102,91),(59,34,69,100)],
    "Gafanhoto": [(24,56,92,72),(83,46,106,65),(12,64,66,72)],
    "Joaninha": [(32,33,96,103),(50,19,77,48)],
    "Libélula": [(13,33,60,57),(68,33,115,57),(20,55,60,71),(68,55,108,71),(60,20,68,106)],
    "Mosquito": [(56,34,72,91),(38,40,60,66),(68,40,90,66),(59,23,69,39)],
}
LINHAS = {
    "Gafanhoto": [((42,67),(28,92),(5,94)),((52,65),(83,88),(95,98)),((98,49),(115,29))],
    "Mosquito": [((61,61),(30,83),(20,101)),((67,61),(98,83),(108,101)),((58,63),(28,52),(11,57)),((68,63),(100,52),(117,57))],
    "Borboleta": [((62,36),(43,15)),((66,36),(85,15))],
}


def dimensoes(w, h):
    if not (24 <= w <= 2500 and 24 <= h <= 2500):
        raise ValueError("Use uma imagem estática com lados entre 24 e 2.500 px.")


def validar_png(raw):
    """Verifica estrutura, CRC, dimensões e ausência de quadros animados."""
    pos, tem_dados, primeiro = 8, False, True
    while pos + 12 <= len(raw):
        tamanho, = unpack(">I", raw[pos:pos + 4])
        fim = pos + 12 + tamanho
        if fim > len(raw):
            break
        tipo = raw[pos + 4:pos + 8]
        dados = raw[pos + 8:fim - 4]
        crc, = unpack(">I", raw[fim - 4:fim])
        if crc32(tipo + dados) != crc:
            break
        if primeiro:
            if tipo != b"IHDR" or tamanho != 13:
                break
            dimensoes(*unpack(">II", dados[:8]))
            primeiro = False
        elif tipo == b"IHDR" or tipo in (b"acTL", b"fcTL", b"fdAT"):
            raise ValueError("Use uma imagem PNG estática.")
        if tipo == b"IDAT":
            tem_dados = True
        if tipo == b"IEND":
            if tamanho == 0 and tem_dados and fim == len(raw):
                return
            break
        pos = fim
    raise ValueError("Formato inválido. Use PNG ou JPEG íntegro.")


def validar_jpeg(raw):
    """Leitura limitada aos segmentos de cabeçalho antes da decodificação."""
    if not raw.endswith(b"\xff\xd9"):
        raise ValueError("Formato inválido. Use PNG ou JPEG íntegro.")
    pos = 2
    while pos + 3 < len(raw) and raw[pos] == 255:
        while pos < len(raw) and raw[pos] == 255:
            pos += 1
        if pos + 2 >= len(raw):
            break
        marcador = raw[pos]
        pos += 1
        tamanho, = unpack(">H", raw[pos:pos + 2])
        if tamanho < 2 or pos + tamanho > len(raw):
            break
        if marcador in (0xC0, 0xC1, 0xC2):
            if tamanho < 8:
                break
            h, w = unpack(">HH", raw[pos + 3:pos + 7])
            dimensoes(w, h)
            return
        pos += tamanho
    raise ValueError("Formato inválido. Use PNG ou JPEG íntegro.")


def ilustração(classe, semente):
    # Aleatoriedade determinística exclusiva dos desenhos de teste, sem uso criptográfico.
    rng = Random(semente)  # nosec B311
    im = np.full((128, 128), rng.randint(225, 255), dtype=np.uint8)
    tinta = rng.randint(0, 38)
    for box in TRACOS[classe]:
        x1, y1, x2, y2 = (v + rng.randint(-3, 3) for v in box)
        cv2.ellipse(im, ((x1 + x2)//2, (y1 + y2)//2),
                    ((x2 - x1)//2, (y2 - y1)//2), 0, 0, 360, tinta, -1)
    for line in LINHAS.get(classe, []):
        cv2.polylines(im, [np.array(line, dtype=np.int32)], False, tinta, rng.randint(2, 5))
    branco = rng.randint(225, 255)
    rot = cv2.getRotationMatrix2D((63.5, 63.5), rng.uniform(-14, 14), 1)
    return cv2.warpAffine(im, rot, (128, 128), flags=cv2.INTER_LINEAR, borderValue=branco)


def cinza(im):
    if im.dtype == np.uint16:
        im = (im / 257).astype(np.uint8)
    if im.ndim == 2:
        return im
    if im.shape[2] == 4:
        alpha = im[:, :, 3:4].astype(np.float32) / 255
        im = (im[:, :, :3] * alpha + 255 * (1 - alpha)).astype(np.uint8)
    return cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)


def limitar(im, maximo):
    h, w = im.shape[:2]
    escala = min(1, maximo / max(h, w))
    return cv2.resize(im, (max(1, round(w * escala)), max(1, round(h * escala))),
                      interpolation=cv2.INTER_AREA) if escala < 1 else im


def vetor(im):
    gray = limitar(cinza(im), 512)
    lo, hi = int(gray.min()), int(gray.max())
    if hi - lo < 66:
        return None
    binary = (gray < (lo + hi)/2).astype(np.uint8) * 255
    x, y, w, h = cv2.boundingRect(binary)
    if w < 10 or h < 10 or np.count_nonzero(binary) / binary.size > .92:
        return None
    crop = limitar(binary[y:y+h, x:x+w], 24)
    ch, cw = crop.shape
    canvas = np.zeros((24, 24), dtype=np.uint8)
    y0, x0 = (24 - ch)//2, (24 - cw)//2
    canvas[y0:y0+ch, x0:x0+cw] = crop
    return tuple(float(x)/255 for x in canvas.ravel())


@lru_cache(maxsize=1)
def exemplos():
    return tuple((classe, vetor(ilustração(classe, 1000+i))) for classe in CLASSES for i in range(28))


def classificar(im):
    v = vetor(im)
    if v is None:
        return {"classe": None, "motivo": "imagem sem forma ou contraste suficiente"}
    dist = {}
    for c, w in exemplos():
        erro = fsum((a-b)**2 for a,b in zip(v,w))/len(v)
        dist[c] = min(dist.get(c, 1), erro)
    ordem = sorted(dist, key=dist.get)
    melhor, seguinte = ordem[:2]
    erro = dist[melhor]
    margem = dist[seguinte] - erro
    if erro > .14 or margem < .018:
        return {"classe": None, "motivo": "fora do padrão didático ou resultado ambíguo"}
    return {"classe": melhor, "distancia": round(erro, 4), "margem": round(margem, 4)}


def abrir(raw):
    if not 0 < len(raw) <= LIMITE_BYTES:
        raise ValueError("O arquivo precisa ter até 2 MiB e não pode estar vazio.")
    if raw.startswith(PNG):
        validar_png(raw)
        modo = cv2.IMREAD_UNCHANGED
    elif raw.startswith(b"\xff\xd8"):
        validar_jpeg(raw)
        modo = cv2.IMREAD_COLOR  # Respeita a orientação EXIF em JPEG.
    else:
        raise ValueError("Formato inválido. Use PNG ou JPEG íntegro.")
    try:
        im = cv2.imdecode(np.frombuffer(raw, dtype=np.uint8), modo)
    except cv2.error as exc:
        raise ValueError("Formato inválido. Use PNG ou JPEG íntegro.") from exc
    if im is None:
        raise ValueError("Formato inválido. Use PNG ou JPEG íntegro.")
    dimensoes(im.shape[1], im.shape[0])
    return im


def png(im):
    ok, dados = cv2.imencode(".png", im)
    if not ok:
        raise ValueError("Não foi possível gerar o exemplo.")
    return dados.tobytes()


def avaliar():
    resultado = {c: {s: 0 for s in (*CLASSES, "Abstenção")} for c in CLASSES}
    for c in CLASSES:
        for n in range(3000, 3030):
            p = classificar(ilustração(c, n))["classe"]
            resultado[c][p or "Abstenção"] += 1
    return resultado
