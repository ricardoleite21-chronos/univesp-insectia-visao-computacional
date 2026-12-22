from io import BytesIO
import unittest
from PIL import Image
from app import app
from modelo import CLASSES,ilustração,avaliar,LIMITE_BYTES


def png(im):
    s=BytesIO()
    im.save(s,format="PNG")
    return s.getvalue()


class Teste(unittest.TestCase):
    def setUp(self): self.app=app.test_client()

    def post(self,raw,path="/api/classificar",ext="png"):
        return self.app.post(path,data={"imagem":(BytesIO(raw),f"amostra.{ext}")})

    def test_home(self):
        r=self.app.get("/")
        self.assertEqual(r.status_code,200)
        self.assertIn(b'name="imagem"',r.data)
        self.assertIn(b'/demo/4.png',r.data)

    def test_arquivo_obrigatorio(self):
        self.assertEqual(self.app.post("/api/classificar").status_code,400)

    def test_nao_confia_extensao(self):
        self.assertEqual(self.post(b"nao e PNG").status_code,400)
        self.assertEqual(self.post(png(ilustração("Joaninha",5550)),ext="jpg").status_code,200)

    def test_excesso_bytes(self):
        self.assertEqual(self.app.post("/api/classificar",data=b"x"*(LIMITE_BYTES+100000),content_type="application/octet-stream").status_code,413)

    def test_dimensoes(self):
        self.assertEqual(self.post(png(Image.new("L",(23,120)))).status_code,400)

    def test_fundo_inconclusivo(self):
        r=self.post(png(Image.new("L",(128,128),255)))
        self.assertIsNone(r.json["resultado"]["classe"])

    def test_todos_exemplos_endpoint(self):
        for i,c in enumerate(CLASSES):
            r=self.app.get(f"/demo/{i}.png"); self.assertEqual(r.mimetype,"image/png")
            self.assertEqual(self.post(r.data).json["resultado"]["classe"],c)
            r.close()
        self.assertEqual(self.app.get("/demo/5.png").status_code,404)

    def test_fluxo_html(self):
        r=self.post(png(ilustração("Libélula",6001)),path="/classificar")
        self.assertEqual(r.status_code,200)
        self.assertIn(b'role="status"',r.data)

    def test_regressao_sintetica(self):
        matriz=avaliar()
        self.assertEqual(sum(sum(v.values()) for v in matriz.values()),150)
        self.assertGreaterEqual(sum(row[c] for c,row in matriz.items()),130)

if __name__=="__main__": unittest.main()
