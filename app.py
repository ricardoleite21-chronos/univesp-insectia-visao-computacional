from io import BytesIO
from flask import Flask, Request, abort, jsonify, render_template, request, send_file
from modelo import abrir, classificar, CLASSES, ilustração, LIMITE_BYTES, png

class MemoryRequest(Request):
    def _get_file_stream(self, total_content_length, content_type, filename=None, content_length=None):
        return BytesIO()

app = Flask(__name__)
app.request_class = MemoryRequest
app.config.update(MAX_CONTENT_LENGTH=LIMITE_BYTES+64*1024, MAX_FORM_MEMORY_SIZE=64*1024, MAX_FORM_PARTS=3)

@app.after_request
def cabecalhos(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = "default-src 'self'; img-src 'self' blob:; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"
    response.headers["Cache-Control"] = "no-store"
    return response

def resposta(r=None, erro=None, codigo=200, amostra=None):
    if request.path.startswith("/api/"):
        return jsonify(resultado=r, erro=erro), codigo
    return render_template("index.html", r=r, erro=erro, classes=CLASSES, amostra=amostra), codigo

@app.errorhandler(413)
def grande(_):
    return resposta(erro="Envio acima do limite de 2 MiB.", codigo=413)

@app.get("/")
def index():
    return resposta()

@app.post("/classificar", endpoint="upload_html")
@app.post("/api/classificar")
def upload():
    arquivo = request.files.get("imagem")
    if not arquivo:
        return resposta(erro="Selecione uma imagem PNG ou JPEG.", codigo=400)
    try:
        im = abrir(arquivo.stream.read(LIMITE_BYTES+1))
    except ValueError as e:
        return resposta(erro=str(e), codigo=400)
    return resposta(r=classificar(im))

@app.get("/demo/<int:indice>.png")
def demo(indice):
    if indice >= len(CLASSES):
        abort(404)
    return send_file(BytesIO(png(ilustração(CLASSES[indice], 5800+indice))), mimetype="image/png")

@app.post("/exemplo/<int:indice>")
def exemplo(indice):
    if indice >= len(CLASSES):
        abort(404)
    return resposta(r=classificar(ilustração(CLASSES[indice], 5800+indice)), amostra=indice)

def main():
    app.run(host="127.0.0.1", port=8000)

if __name__ == "__main__":
    main()
