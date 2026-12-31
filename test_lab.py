from struct import pack
from zlib import crc32
import runpy
from unittest.mock import patch

import cv2
import numpy as np
import pytest

from app import app, main
from modelo import (CLASSES, PNG, LIMITE_BYTES, abrir, avaliar, cinza, classificar,
                    dimensoes, ilustração, limitar, png, validar_jpeg, validar_png, vetor)

@pytest.fixture
def client():
    return app.test_client()

def post(client, raw, path="/api/classificar", ext="png"):
    boundary = "insectia-test-boundary"
    prefix = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"imagem\"; filename=\"amostra.{ext}\""
        "\r\nContent-Type: application/octet-stream\r\n\r\n"
    ).encode()
    body = prefix + raw + f"\r\n--{boundary}--\r\n".encode()
    return client.post(path, data=body, content_type=f"multipart/form-data; boundary={boundary}")

def chunk(tipo, dados=b""):
    return pack(">I", len(dados)) + tipo + dados + pack(">I", crc32(tipo+dados))

def jpeg(im):
    ok, data = cv2.imencode(".jpg", im)
    assert ok
    return data.tobytes()

def test_home(client):
    r = client.get("/")
    assert r.status_code == 200 and b'name="imagem"' in r.data
    assert b'action="/classificar"' in r.data and b'/demo/4.png' in r.data
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert r.headers["Cache-Control"] == "no-store"
    assert "frame-ancestors 'none'" in r.headers["Content-Security-Policy"]
    with client.get("/static/style.css") as response:
        assert response.status_code == 200

def test_arquivo_obrigatorio(client):
    assert client.post("/api/classificar").status_code == 400

def test_nao_confia_extensao(client):
    assert post(client, b"nao e PNG").status_code == 400
    assert post(client, png(ilustração("Joaninha", 5550)), ext="jpg").json["resultado"]["classe"] == "Joaninha"

def test_excesso_bytes(client):
    r = client.post("/api/classificar", data=b"x"*(LIMITE_BYTES+100000), content_type="application/octet-stream")
    assert r.status_code == 413
    assert post(client, b"x"*(LIMITE_BYTES+1)).status_code == 400

def test_dimensoes(client):
    assert post(client, png(np.zeros((120, 23), np.uint8))).status_code == 400
    assert post(client, png(np.zeros((2501, 24), np.uint8))).status_code == 400
    dimensoes(24, 2500)

def test_fundo_inconclusivo(client):
    r = post(client, png(np.full((128,128), 255, np.uint8)))
    assert r.json["resultado"]["classe"] is None

@pytest.mark.parametrize("i,c", list(enumerate(CLASSES)))
def test_todos_exemplos_endpoint(client, i, c):
    r = client.get(f"/demo/{i}.png")
    assert r.mimetype == "image/png"
    assert post(client, r.data).json["resultado"]["classe"] == c
    assert c.encode() in client.post(f"/exemplo/{i}").data
    r.close()

def test_exemplo_invalido(client):
    assert client.get("/demo/5.png").status_code == 404
    assert client.post("/exemplo/5").status_code == 404

def test_fluxo_html(client):
    r = post(client, png(ilustração("Libélula",6001)), path="/classificar")
    assert r.status_code == 200 and b'role="status"' in r.data
    assert b'role="alert"' in post(client, "inválido".encode(), path="/classificar").data

def test_jpeg(client):
    r = post(client, jpeg(ilustração("Borboleta",5800)), ext="jpeg")
    assert r.status_code == 200 and r.json["resultado"]["classe"] == "Borboleta"

def test_regressao_sintetica():
    matriz = avaliar()
    assert sum(sum(v.values()) for v in matriz.values()) == 150
    assert sum(row[c] for c,row in matriz.items()) == 150
    assert sum(row["Abstenção"] for row in matriz.values()) == 0

def test_cinza_transparencia_e_16bits():
    raw = np.zeros((24,24,4), np.uint8)
    raw[0,0,3] = 255
    gray = cinza(abrir(png(raw)))
    assert gray[0,0] == 0 and gray[1,1] == 255
    assert cinza(np.full((24,24),65535,np.uint16)).max() == 255
    assert cinza(np.full((24,24,3),100,np.uint8)).min() == 100

def test_limitar_e_forma():
    assert limitar(np.zeros((600,300), np.uint8),512).shape == (512,256)
    im = np.full((64,64),255,np.uint8); im[2:6,2:6] = 0
    assert vetor(im) is None
    im = np.zeros((64,64),np.uint8); im[0,0] = 255
    assert vetor(im) is None
    im = np.full((128,128),255,np.uint8); im[20:108,20:108] = 0
    assert classificar(im)["classe"] is None

def test_arquivo_vazio():
    with pytest.raises(ValueError, match="não pode estar vazio"):
        abrir(b"")

def test_png_truncado_crc_e_animacao():
    raw = png(ilustração("Joaninha",5802))
    for bad in (raw[:-2], raw[:33]+raw[33:35], PNG + chunk(b"IDAT"), raw+b"trailing", PNG+pack(">I",999)+b"IHDR"+b"12345678"):
        with pytest.raises(ValueError):
            validar_png(bad)
    bad = bytearray(raw); bad[32] ^= 1
    with pytest.raises(ValueError):
        validar_png(bytes(bad))
    for tipo in (b"acTL", b"fcTL", b"fdAT", b"IHDR"):
        with pytest.raises(ValueError, match="estática"):
            validar_png(raw[:33]+chunk(tipo, b"12345678")+raw[33:])

@pytest.mark.parametrize("raw", [b"\xff\xd8", b"\xff\xd8\x00\xff\xd9", b"\xff\xd8\xff\xe0\x00\x01\xff\xd9",
                                 b"\xff\xd8\xff\xc0\x00\x04\x00\x00\xff\xd9",
                                 b"\xff\xd8\xff\xff\xff\xd9",
                                 b"\xff\xd8\xff\xff\xff\xff\xd9"])
def test_jpeg_invalido(raw):
    with pytest.raises(ValueError):
        validar_jpeg(raw)

def test_decoder_falhas():
    raw = png(ilustração("Joaninha", 5802))
    with patch("modelo.cv2.imdecode", side_effect=cv2.error("decodificador")):
        with pytest.raises(ValueError):
            abrir(raw)
    with patch("modelo.cv2.imdecode", return_value=None):
        with pytest.raises(ValueError):
            abrir(raw)
    with patch("modelo.cv2.imencode", return_value=(False,None)):
        with pytest.raises(ValueError):
            png(np.zeros((24,24), np.uint8))

def test_main_local():
    with patch("flask.Flask.run") as run:
        main()
        run.assert_called_once_with(host="127.0.0.1", port=8000)
    with patch("flask.Flask.run") as run:
        runpy.run_path("app.py", run_name="__main__")
        run.assert_called_once_with(host="127.0.0.1", port=8000)

def test_cli(capsys):
    runpy.run_path("avaliar.py", run_name="__main__")
    import json
    matriz = json.loads(capsys.readouterr().out)
    assert sum(row[c] for c,row in matriz.items()) == 150
