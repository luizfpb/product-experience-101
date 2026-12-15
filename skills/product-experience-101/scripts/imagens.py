"""Comparar duas capturas PNG pelos pixels, e não pelos bytes do arquivo.

Uso:
  python imagens.py ANTES.png DEPOIS.png [--json]

Saída 0 quando os pixels são iguais, 1 quando diferem, 2 quando a entrada é
inválida ou a comparação não pôde ser feita com segurança. Igualdade prova que
nada mudou naquela captura. Diferença não prova melhoria.

Decodifica apenas PNG de 8 bits sem entrelaçamento, o formato usual de capturas
de tela. Para os demais, avisa e pede conferência visual.
"""
import argparse
import hashlib
from itertools import accumulate
import json
from operator import add
from pathlib import Path
import struct
import sys
import zlib

ASSINATURA = b"\x89PNG\r\n\x1a\n"
LIMITE_ARQUIVO = 64 * 1024 * 1024
LIMITE_PIXELS = 96 * 1024 * 1024
CANAIS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
NOMES = {0: "cinza", 2: "RGB", 3: "paleta", 4: "cinza com alfa", 6: "RGBA"}
_M255 = (255).__and__


class Indecifravel(ValueError):
    """A estrutura é válida, mas os pixels não podem ser comparados aqui."""


def ler(caminho):
    """Validar a estrutura do arquivo e devolver cabeçalho e blocos críticos."""
    caminho = Path(caminho)
    nome = caminho.name
    if not caminho.is_file() or caminho.stat().st_size > LIMITE_ARQUIVO:
        raise ValueError("captura ausente ou maior que 64 MiB: " + nome)
    img = caminho.read_bytes()
    if not img.startswith(ASSINATURA) or img[12:16] != b"IHDR":
        raise ValueError("cabeçalho PNG ausente: " + nome)
    pos, fim, cabecalho = 8, False, None
    idat, extras = [], {}
    while pos + 12 <= len(img):
        tam = int.from_bytes(img[pos:pos + 4], "big")
        prox = pos + 12 + tam
        tipo = img[pos + 4:pos + 8]
        if prox > len(img) or zlib.crc32(img[pos + 4:prox - 4]) != int.from_bytes(img[prox - 4:prox], "big"):
            raise ValueError("captura truncada ou corrompida: " + nome)
        corpo = img[pos + 8:prox - 4]
        if tipo == b"IHDR":
            if tam != 13 or min(struct.unpack(">II", corpo[:8])) == 0:
                raise ValueError("dimensões PNG inválidas: " + nome)
            cabecalho = struct.unpack(">IIBBBBB", corpo)
        elif tipo == b"IDAT":
            idat.append(corpo)
        elif tipo in (b"PLTE", b"tRNS"):
            extras[tipo] = corpo
        pos = prox
        if tipo == b"IEND" and tam == 0:
            fim = True
            break
    if not (cabecalho and fim and any(idat)):
        raise ValueError("estrutura PNG incompleta: " + nome)
    largura, altura, bits, cor, _, _, entrelacado = cabecalho
    return {
        "nome": nome, "largura": largura, "altura": altura, "bits": bits, "cor": cor,
        "entrelacado": entrelacado, "idat": b"".join(idat),
        "plte": extras.get(b"PLTE"), "trns": extras.get(b"tRNS"),
        "bytes": hashlib.sha256(img).hexdigest(),
    }


def _desfiltrar(dados, largura, altura, bpp):
    passo = largura * bpp
    if len(dados) != altura * (passo + 1):
        raise Indecifravel("tamanho dos dados não corresponde às dimensões")
    saida = bytearray(altura * passo)
    anterior = bytes(passo)
    pos = 0
    for y in range(altura):
        tipo = dados[pos]
        linha = dados[pos + 1:pos + 1 + passo]
        pos += passo + 1
        if tipo == 0:
            atual = linha
        elif tipo == 1:
            atual = bytearray(passo)
            for c in range(bpp):
                atual[c::bpp] = bytes(map(_M255, accumulate(linha[c::bpp])))
        elif tipo == 2:
            atual = bytes(map(_M255, map(add, linha, anterior)))
        elif tipo == 3:
            atual = bytearray(linha)
            for i in range(passo):
                esq = atual[i - bpp] if i >= bpp else 0
                atual[i] = (linha[i] + ((esq + anterior[i]) >> 1)) & 255
        elif tipo == 4:
            atual = bytearray(linha)
            for i in range(passo):
                a = atual[i - bpp] if i >= bpp else 0
                b = anterior[i]
                c = anterior[i - bpp] if i >= bpp else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - c - c)
                pred = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                atual[i] = (linha[i] + pred) & 255
        else:
            raise Indecifravel("filtro de linha desconhecido")
        saida[y * passo:(y + 1) * passo] = atual
        anterior = bytes(atual)
    return bytes(saida)


def pixels(info):
    """Devolver os pixels como RGBA de 8 bits, ou levantar Indecifravel."""
    largura, altura, cor = info["largura"], info["altura"], info["cor"]
    if info["bits"] != 8 or info["entrelacado"] or cor not in CANAIS:
        raise Indecifravel("formato fora do suporte (só 8 bits sem entrelaçamento)")
    if cor in (0, 2) and info["trns"]:
        raise Indecifravel("transparência por cor-chave não é suportada")
    bpp = CANAIS[cor]
    bruto = largura * altura * (bpp + 1)
    if largura * altura * 4 > LIMITE_PIXELS:
        raise Indecifravel("imagem grande demais para decodificar com segurança")
    try:
        motor = zlib.decompressobj()
        dados = motor.decompress(info["idat"], bruto + 1)
    except zlib.error as erro:
        raise Indecifravel("dados comprimidos inválidos") from erro
    if len(dados) > bruto or motor.unconsumed_tail:
        raise Indecifravel("dados maiores que as dimensões declaradas")
    plano = _desfiltrar(dados, largura, altura, bpp)
    total = largura * altura
    saida = bytearray(b"\xff" * (total * 4))
    if cor == 6:
        return plano
    if cor == 2:
        for c in range(3):
            saida[c::4] = plano[c::3]
    elif cor in (0, 4):
        cinza = plano[0::bpp]
        saida[0::4] = saida[1::4] = saida[2::4] = cinza
        if cor == 4:
            saida[3::4] = plano[1::2]
    else:
        paleta = info["plte"] or b""
        if not paleta or len(paleta) % 3 or max(plano, default=0) >= len(paleta) // 3:
            raise Indecifravel("paleta ausente ou incompatível")
        for c in range(3):
            saida[c::4] = plano.translate(paleta[c::3].ljust(256, b"\0"))
        saida[3::4] = plano.translate((info["trns"] or b"").ljust(256, b"\xff"))
    return bytes(saida)


def identidade(caminho):
    """Devolver (info, digest dos pixels ou None, motivo quando não decodificou)."""
    info = ler(caminho)
    try:
        rgba = pixels(info)
    except Indecifravel as erro:
        return info, None, str(erro)
    cabeca = struct.pack(">II", info["largura"], info["altura"])
    return info, hashlib.sha256(cabeca + rgba).hexdigest(), ""


def comparar(antes, depois):
    """Comparar duas capturas. O resultado diz o que foi possível afirmar."""
    a, b = ler(antes), ler(depois)
    saida = {
        "antes": _descrever(a), "depois": _descrever(b),
        "bytes_iguais": a["bytes"] == b["bytes"], "pixels_iguais": None,
        "mesmas_dimensoes": (a["largura"], a["altura"]) == (b["largura"], b["altura"]),
        "pixels_diferentes": None, "total_pixels": None, "regiao": None, "limite": "",
    }
    if saida["bytes_iguais"]:
        saida["pixels_iguais"] = True
        return saida
    if not saida["mesmas_dimensoes"]:
        saida["pixels_iguais"] = False
        saida["limite"] = "dimensões diferentes: as capturas não foram feitas nas mesmas condições"
        return saida
    try:
        pa, pb = pixels(a), pixels(b)
    except Indecifravel as erro:
        saida["limite"] = f"pixels não comparados ({erro}): conferir visualmente"
        return saida
    saida["total_pixels"] = a["largura"] * a["altura"]
    if pa == pb:
        saida["pixels_iguais"] = True
        saida["pixels_diferentes"] = 0
        return saida
    passo = a["largura"] * 4
    diferentes, x0, x1, y0, y1 = 0, a["largura"], -1, a["altura"], -1
    for y in range(a["altura"]):
        la, lb = pa[y * passo:(y + 1) * passo], pb[y * passo:(y + 1) * passo]
        if la == lb:
            continue
        y0, y1 = min(y0, y), y
        for x in range(a["largura"]):
            if la[x * 4:x * 4 + 4] != lb[x * 4:x * 4 + 4]:
                diferentes += 1
                x0, x1 = min(x0, x), max(x1, x)
    saida.update(pixels_iguais=False, pixels_diferentes=diferentes, regiao=[x0, y0, x1, y1])
    return saida


def _descrever(info):
    return {"arquivo": info["nome"], "largura": info["largura"], "altura": info["altura"],
            "bits": info["bits"], "cor": NOMES.get(info["cor"], str(info["cor"]))}


def _texto(r):
    linhas = []
    for lado in ("antes", "depois"):
        d = r[lado]
        linhas.append(f"{d['arquivo']}: {d['largura']}x{d['altura']}, {d['bits']} bits, {d['cor']}")
    if r["pixels_iguais"]:
        if r["bytes_iguais"]:
            linhas.append("Arquivos idênticos byte a byte.")
        else:
            linhas.append("Pixels idênticos. Os arquivos só diferem em metadados ou compressão.")
        linhas.append("Nada mudou nesta captura. Isso não é evidência de alteração.")
    elif r["pixels_iguais"] is None:
        linhas.append("Arquivos diferentes em bytes. " + r["limite"] + ".")
    elif r["pixels_diferentes"] is None:
        linhas.append("Pixels diferentes: " + r["limite"] + ".")
    else:
        parte = 100 * r["pixels_diferentes"] / r["total_pixels"]
        x0, y0, x1, y1 = r["regiao"]
        linhas.append(f"Pixels diferentes: {r['pixels_diferentes']} de {r['total_pixels']} "
                      f"({parte:.2f}%). Região x {x0} a {x1}, y {y0} a {y1}.")
        linhas.append("Diferença de pixels não prova melhoria. Descrever a mudança observável e a prova da tarefa.")
    return "\n".join(linhas)


def main():
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("antes", type=Path)
    ap.add_argument("depois", type=Path)
    ap.add_argument("--json", action="store_true", help="imprimir o resultado em JSON")
    args = ap.parse_args()
    try:
        r = comparar(args.antes, args.depois)
    except (OSError, ValueError) as erro:
        print("Erro:", erro, file=sys.stderr)
        return 2
    print(json.dumps(r, ensure_ascii=False, indent=2) if args.json else _texto(r))
    if r["pixels_iguais"] is None:
        return 2
    return 0 if r["pixels_iguais"] else 1


if __name__ == "__main__":
    sys.exit(main())
