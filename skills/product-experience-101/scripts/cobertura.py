"""Cruzar inventário e evidências locais sem inferir qualidade visual."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import zlib


ESTADOS = ("pendente", "bloqueada", "previa", "verificada")
DECISOES = ("redesenhada", "integrada", "mantida", "nova")
EXEMPLOS = {"...", "todo", "ok", "n/a", "sim", "lorem ipsum", "-", "exemplo"}

def campo(row, chave):
    item = row.get(chave)
    if not isinstance(item, str) or item.strip().lower() in EXEMPLOS | {""}:
        raise ValueError("campo inválido ou vazio: " + chave)
    return item.strip()

def ler(arquivo):
    dados = json.loads(arquivo.read_text(encoding="utf-8-sig"))
    if not isinstance(dados, list) or any(not isinstance(i, dict) for i in dados):
        raise ValueError(f"{arquivo.name} precisa ser uma lista de objetos")
    return dados

def captura(pasta, nome):
    alvo = (pasta / nome).resolve()
    if pasta not in alvo.parents or Path(nome).is_absolute() or alvo.suffix.lower() != ".png":
        raise ValueError("use uma captura PNG dentro da pasta de evidências")
    if not alvo.is_file() or alvo.stat().st_size > 67108864:
        raise ValueError("captura ausente ou maior que 64 MiB: " + nome)
    img = alvo.read_bytes()
    if not img.startswith(b"\x89PNG\r\n\x1a\n") or img[12:16] != b"IHDR":
        raise ValueError("cabeçalho PNG ausente: " + nome)
    pos, dados, fim = 8, False, False
    while pos + 12 <= len(img):
        tam = int.from_bytes(img[pos:pos+4], 'big')
        prox = pos + 12 + tam
        tipo = img[pos+4:pos+8]
        if prox > len(img) or zlib.crc32(img[pos+4:prox-4]) != int.from_bytes(img[prox-4:prox], "big"):
            raise ValueError("captura truncada ou corrompida: " + nome)
        if tipo == b"IHDR" and (tam != 13 or min(struct.unpack(">II", img[pos+8:pos+16])) == 0):
            raise ValueError("dimensões PNG inválidas: " + nome)
        dados |= tipo == b"IDAT" and tam > 0
        pos = prox
        if tipo == b"IEND" and tam == 0:
            fim = True
            break
    if not (dados and fim):
        raise ValueError("estrutura PNG incompleta: " + nome)
    return hashlib.sha256(img).digest()

def executar(inventario, evidencias):
    itens, pares = {}, {}
    for item in ler(inventario):
        chave = campo(item, "id")
        if chave in itens:
            raise ValueError("id repetido: " + chave)
        for k in ("tela", "entrada", "perfil", "estado", "tarefa"):
            campo(item, k)
        telas = item.get("dispositivos")
        if (
            not isinstance(telas, list)
            or not telas
            or any(
                not isinstance(d, str) or d.strip().lower() in EXEMPLOS | {""} or d.strip() != d
                for d in telas
            )
            or len(telas) != len(set(telas))
        ):
            raise ValueError("dispositivos inválidos ou repetidos: " + chave)
        if not isinstance(item.get("nova", False), bool):
            raise ValueError("nova deve ser um booleano")
        itens[chave] = item
        for dispositivo in telas:
            pares[(chave, dispositivo)] = None
    if not pares:
        raise ValueError("inventário vazio")
    for row in ler(evidencias):
        k = (campo(row, 'id'), campo(row, 'dispositivo'))
        if k not in pares or pares[k] is not None:
            raise ValueError("registro fora do escopo ou duplicado: " + "/".join(k))
        pares[k] = row
    pasta = evidencias.resolve().parent
    completos, previas, bloqueios, falhas = set(), set(), 0, 0
    hashes, aparelhos = {}, {}
    for k, row in pares.items():
        nome = "/".join(k)
        try:
            if row is None:
                print("Sem registro:", nome)
                continue
            status = campo(row, "status")
            if status not in ESTADOS:
                raise ValueError("status desconhecido")
            if status in ("pendente", "bloqueada"):
                bloqueios += int(status == "bloqueada")
                print(status, nome, campo(row, "motivo"))
                continue
            decisao = campo(row, "decisao")
            if decisao not in DECISOES or (decisao == "nova") != itens[k[0]].get("nova", False):
                raise ValueError("decisão incompatível com o inventário")
            for coluna in ("destino", "mudanca", "teste", "revisao"):
                campo(row, coluna)
            depois = captura(pasta, campo(row, "depois"))
            if decisao != "nova":
                antes = captura(pasta, campo(row, "antes"))
                if depois == antes and decisao != "mantida":
                    raise ValueError("imagens idênticas para uma alteração")
            if decisao == "mantida":
                campo(row, "justificativa")
            if depois in aparelhos and aparelhos[depois] != k[1]:
                raise ValueError("mesma captura final em dispositivos diferentes")
            aparelhos[depois] = k[1]
            if depois in hashes:
                campo(row, "reuso")
                print("Revisar evidência compartilhada:", nome, hashes[depois])
            else:
                hashes[depois] = nome
            (completos if status == "verificada" else previas).add(k)
        except (ValueError, OSError) as erro:
            print("Corrigir", nome, "-", erro)
            falhas += 1
    inteiras = sum(all((i,d) in completos for d in item["dispositivos"]) for i,item in itens.items())
    print(f"Superfícies completas: {inteiras}/{len(itens)}. Pares verificados: {len(completos)}/{len(pares)}.")
    print(f"Prévias: {len(previas)}. Bloqueios: {bloqueios}. Registros inválidos: {falhas}.")
    print("O resultado cobre apenas o inventário declarado. Revisar manualmente imagens, testes e omissões.")
    return 2 if falhas else (0 if len(completos) == len(pares) else 1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventario", type=Path)
    parser.add_argument("evidencias", type=Path)
    args = parser.parse_args()
    try:
        sys.exit(executar(args.inventario, args.evidencias))
    except (OSError, ValueError) as erro:
        print("Erro:", erro, file=sys.stderr)
        sys.exit(2)
