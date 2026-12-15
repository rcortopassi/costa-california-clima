"""Copia cifrada dos comprovantes para o app abrir sem internet.

Le os PDFs da pasta do Drive (Viagem California Hawaii - comprovantes), vira
cada pagina uma imagem JPEG, cifra com AES-GCM (chave tirada do codigo em
COMP_CODIGO, do .env.local, por PBKDF2) e publica em honeymoon/comp/. O site e
publico e os vouchers nao: no servidor e no celular so ficam bytes cifrados; o
app decifra na hora com o codigo guardado no aparelho.

Rodar no Mac quando um comprovante mudar:  python3 _comprovantes_app.py
Grava app/comp.json (indice sem segredo), que a pagina embute."""
import base64, hashlib, json, os, secrets, subprocess, sys, tempfile, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PASTA = Path.home() / "Library/CloudStorage/GoogleDrive-rafael@dfcarvalho.com.br/Meu Drive/Viagem California Hawaii - comprovantes"
ITER = 310000


def _b64(b):
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def main():
    sys.argv.append("--sem-avisar")
    import monitor  # carrega .env.local e o upload
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    codigo = os.environ.get("COMP_CODIGO", "")
    if not codigo:
        print("COMP_CODIGO ausente no .env.local"); return 1
    idx_f = AQUI / "app" / "comp.json"
    velho = json.loads(idx_f.read_text()) if idx_f.exists() else {}
    sal = base64.urlsafe_b64decode(velho["sal"] + "==") if velho.get("sal") else secrets.token_bytes(16)
    chave = hashlib.pbkdf2_hmac("sha256", codigo.encode(), sal, ITER, 32)
    aes = AESGCM(chave)

    def cifra(dados):
        n = secrets.token_bytes(12)
        return n + aes.encrypt(n, dados, None)

    docs, enviados = {}, 0
    publicados = set(velho.get("arquivos", []))
    for pdf in sorted(PASTA.glob("*.pdf")):
        r = subprocess.run(["xattr", "-p", "com.google.drivefs.item-id#S", str(pdf)],
                           capture_output=True, text=True)
        did = r.stdout.strip()
        if not did:
            print("sem id do Drive:", pdf.name); continue
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(["pdftoppm", "-r", "130", "-jpeg", "-jpegopt", "quality=72",
                            str(pdf), f"{t}/p"], check=True)
            paginas = sorted(Path(t).glob("p-*.jpg"), key=lambda p: int(p.stem.split("-")[1]))
            nomes = []
            for p in paginas:
                img = p.read_bytes()
                nome = "comp/" + hashlib.sha256(did.encode() + img).hexdigest()[:20] + ".bin"
                nomes.append(nome)
                if nome not in publicados:
                    if not monitor.upload_pa(cifra(img), nome):
                        print("falhou", nome); return 2
                    enviados += 1
                    time.sleep(1.6)
        docs[did] = {"t": pdf.stem, "p": nomes}
        print(f"{len(nomes)}p {pdf.name}")
    idx = {"sal": _b64(sal), "iter": ITER, "teste": _b64(cifra(b"honeymoon")),
           "docs": docs, "arquivos": sorted({n for d in docs.values() for n in d["p"]})}
    idx_f.write_text(json.dumps(idx, ensure_ascii=False, indent=1))
    print(f"enviados {enviados}; indice com {len(docs)} comprovantes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
