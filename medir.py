#!/usr/bin/env python3
"""Passos 4 e 5: mede o principal contra a reserva, recebe o voto às cegas e anota o resultado no mapa.

  python3 medir.py rodar  medida.yaml            mostra o que vai rodar (não gasta nada)
  python3 medir.py rodar  medida.yaml --sim      roda os dois e grava a página A/B
  python3 medir.py julgar medidas/NOME "1=A 2=empate 3=B"
  python3 medir.py anotar medidas/NOME mapa.yaml PROJETO "TRABALHO" [--sim]

Só o "rodar --sim" chama a sua IA (gasta o limite do seu plano). Nada muda sem o --sim.
"""
import html
import json
import random
import re
import subprocess
import sys
import time
from pathlib import Path

import yaml

LADOS = ("principal", "reserva")


def confere(pedido, saida):
    """A máquina confere links e números da amostra. Só link sumido pesa no veredito: número muda de formato
    na tradução (16h vira 4 p.m.) e some num resumo, então é aviso para quem vota."""
    links = set(re.findall(r"https?://[^\s\"'<>)\]]+[^\s\"'<>)\].,;:]", pedido))
    numeros = set(re.findall(r"\d+", pedido))
    return {"links_faltando": len([l for l in links if l not in saida]),
            "numeros_faltando": len(numeros - set(re.findall(r"\d+", saida)))}


def rodar(arquivo, sim):
    arquivo = Path(arquivo)
    m = yaml.safe_load(arquivo.read_text())
    amostras = [arquivo.parent / a for a in m["amostras"]]
    faltam = [str(a) for a in amostras if not a.is_file()]
    if faltam:
        sys.exit("Não achei a amostra: " + ", ".join(faltam))
    print(f"{m['nome']}: {len(amostras)} amostra(s) x 2 = {2 * len(amostras)} chamadas")
    for lado in LADOS:
        print(f"  {lado}: {m[lado]['nome']}  ->  {m[lado]['comando']}")
    if not sim:
        print("Nada rodou. Repita com --sim para rodar (gasta o limite do seu plano).")
        return
    pasta = arquivo.parent / "medidas" / m["nome"]
    if (pasta / "chave.json").exists():
        sys.exit(f"Já existe uma medida em {pasta}. Mude o nome na medida ou apague a pasta.")
    pasta.mkdir(parents=True, exist_ok=True)
    chave, numeros, pagina = {}, [], [
        '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">',
        "<title>A ou B</title><style>body{font:16px/1.5 sans-serif;margin:16px}pre{white-space:pre-wrap;"
        "border:1px solid #999;border-radius:8px;padding:12px}.p{display:grid;gap:16px;"
        "grid-template-columns:repeat(auto-fit,minmax(280px,1fr))}</style>",
        "<h1>Qual é melhor: A, B ou empate?</h1>"]
    for n, amostra in enumerate(amostras, 1):
        texto = amostra.read_text()
        pedido = f"{m['pedido']}\n\n{texto}"
        saidas = {}
        for lado in LADOS:
            ini = time.time()
            try:
                p = subprocess.run(m[lado]["comando"], shell=True, input=pedido, capture_output=True,
                                   text=True, timeout=m.get("limite_segundos", 600), cwd=arquivo.parent)
                saida, ok = p.stdout, p.returncode == 0 and bool(p.stdout.strip())
            except subprocess.TimeoutExpired:
                saida, ok = "", False
            saidas[lado] = saida if ok else "(não entregou)"
            numeros.append({"amostra": n, "lado": lado, "entregou": ok, "segundos": round(time.time() - ini, 1),
                            **(confere(texto, saida) if ok else {})})
        print(f"  amostra {n} de {len(amostras)}: pronta", flush=True)
        ordem = random.sample(LADOS, 2)
        chave[str(n)] = dict(zip("AB", ordem))
        pagina.append(f"<h2>{n}. {html.escape(amostra.name)}</h2><details><summary>Original</summary>"
                      f"<pre>{html.escape(pedido)}</pre></details><div class='p'>")
        pagina += [f"<div><h3>{letra}</h3><pre>{html.escape(saidas[lado])}</pre></div>"
                   for letra, lado in zip("AB", ordem)]
        pagina.append("</div>")
    (pasta / "comparar.html").write_text("\n".join(pagina))
    (pasta / "resultado.json").write_text(json.dumps(numeros, ensure_ascii=False, indent=1))
    (pasta / "chave.json").write_text(json.dumps(chave, indent=1))
    (pasta / "nomes.json").write_text(json.dumps({l: m[l]["nome"] for l in LADOS}, ensure_ascii=False))
    falhas = sum(not n["entregou"] for n in numeros)
    if falhas:
        print(f"{falhas} resposta(s) NÃO entregue(s). O julgar mostra de que lado.")
    print(f"\nAbra {pasta / 'comparar.html'} e vote. Não abra chave.json nem resultado.json antes.")


def veredito(numeros, perdas, total):
    """reprovado: a reserva falha ou perde na maioria; com perda: perde em alguma; aprovado: nenhuma."""
    res = [n for n in numeros if n["lado"] == "reserva"]
    if not all(n["entregou"] for n in res) or perdas * 2 > total:
        return "reprovado"
    if perdas or any(n["links_faltando"] for n in res):
        return "com perda"
    return "aprovado"


def julgar(pasta, texto):
    pasta = Path(pasta)
    chave = json.loads((pasta / "chave.json").read_text())
    votos = dict(re.findall(r"(\d+)\s*=\s*(A|B|empate)\b", texto, re.I))
    if set(votos) != set(chave):
        sys.exit(f"Vote em todas as amostras ({', '.join(chave)}), por exemplo: \"1=A 2=empate\"")
    placar = {"principal": 0, "reserva": 0, "empate": 0}
    for n, v in votos.items():
        placar["empate" if v.lower() == "empate" else chave[n][v.upper()]] += 1
    numeros = json.loads((pasta / "resultado.json").read_text())
    v = veredito(numeros, placar["principal"], len(chave))
    (pasta / "veredito.json").write_text(json.dumps({"votos": votos, "placar": placar, "veredito": v}, indent=1))
    for lado in LADOS:
        r = [n for n in numeros if n["lado"] == lado]
        print(f"{lado}: melhor em {placar[lado]} de {len(chave)}; entregou {sum(n['entregou'] for n in r)} de "
              f"{len(r)}; {sum(n['segundos'] for n in r):.0f} s no total")
    sumidos = sum(n.get("numeros_faltando", 0) for n in numeros if n["lado"] == "reserva")
    if sumidos:
        print(f"aviso: {sumidos} número(s) da amostra não aparecem iguais na reserva; confira se é só formato")
    print(f"empates: {placar['empate']}\nveredito da reserva: {v}")


def anotar(pasta, mapa, projeto, trabalho, sim):
    v = json.loads((Path(pasta) / "veredito.json").read_text())["veredito"]
    mapa = Path(mapa)
    linhas, atual, achou = mapa.read_text().split("\n"), None, None
    for i, l in enumerate(linhas):
        titulo = re.match(r"  (\S.*?):\s*(?:#.*)?$", l)
        if titulo:
            atual = titulo[1]
        elif atual == projeto and re.search(r"-\s*\{trabalho:\s*[\"']?" + re.escape(trabalho) + r"[\"']?\s*[,}]", l):
            achou = i
    if achou is None:
        sys.exit(f"Não achei \"{trabalho}\" em {projeto} (a linha precisa ser no formato - {{trabalho: ...}}).")
    dados = yaml.safe_load(linhas[achou].strip())[0]
    if dados.get("backup") == "nenhum":
        sys.exit("Essa linha está com backup: nenhum. Escreva a reserva medida antes de anotar.")
    nova = re.sub(r",\s*teste:\s*(?:com perda|aprovado)(?=\s*[,}])", "", linhas[achou])
    if v != "reprovado":
        nova = re.sub(r"\}(\s*(?:#.*)?)$", lambda g: f", teste: {v}}}{g[1]}", nova)
    yaml.safe_load(nova.strip())  # nunca gravar linha quebrada
    nomes = json.loads((Path(pasta) / "nomes.json").read_text())
    print(f"a medida comparou: {nomes['principal']} x {nomes['reserva']}\n"
          f"a linha do mapa:   {dados.get('principal', '(configuração)')} x {dados.get('backup', '(configuração)')}\n"
          "Só grave se for o mesmo par.")
    print(f"veredito: {v}\nantes:  {linhas[achou].strip()}\ndepois: {nova.strip()}")
    if not sim:
        print("Nada mudou. Repita com --sim para gravar no mapa.")
        return
    linhas[achou] = nova
    mapa.write_text("\n".join(linhas))
    print(f"Gravado em {mapa}. A troca na sua ferramenta continua sendo sua.")


def comando():
    sim = "--sim" in sys.argv
    a = [x for x in sys.argv[1:] if x != "--sim"]
    if len(a) == 2 and a[0] == "rodar":
        rodar(a[1], sim)
    elif len(a) == 3 and a[0] == "julgar":
        julgar(a[1], a[2])
    elif len(a) == 5 and a[0] == "anotar":
        anotar(*a[1:], sim)
    else:
        sys.exit(__doc__)


def main():
    try:
        comando()
    except FileNotFoundError as e:
        sys.exit(f"Não achei {e.filename}.")


if __name__ == "__main__":
    main()
