#!/usr/bin/env python3
"""Testes do auditar.py numa pasta vazia, sem nenhuma configuração do autor. Uso: python3 teste.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
MAPA = """projetos:
  p:
    - {trabalho: A, principal: X, backup: nenhum}
    - {trabalho: B, principal: X, backup: Y (à mão)}
    - {trabalho: C, principal: X, backup: X}
    - {trabalho: D, env: IMAGEM}
    - {trabalho: E, principal: Claude (texto), backup: Claude (outra conversa)}
    - {trabalho: F, principal: X, backup: nenhum, segue: true}
    - {trabalho: G, principal: X, backup: Y, teste: com perda}
    - {trabalho: H, principal: X, backup: Y, teste: aprovado}
    - {trabalho: I, principal: X, backup: Y (à mão), teste: aprovado}
"""
ENV = "INEMA_IMAGEM_MOTOR=claude\nINEMA_IMAGEM_MODELO=m1\nINEMA_IMAGEM_RESERVA=claude:m2\n"


def roda(casa, *args):
    return subprocess.run([sys.executable, str(AQUI / "auditar.py"), *args], capture_output=True, text=True,
                          env={**os.environ, "HOME": str(casa)})


def testa_medir(casa):
    def med(*a):
        return subprocess.run([sys.executable, str(AQUI / "medir.py"), *a], capture_output=True, text=True, cwd=casa)

    (casa / "a.txt").write_text("Pedido 4821 em https://exemplo.com/p.")
    (casa / "m.yaml").write_text("nome: t\npedido: copie\namostras: [a.txt]\n"
                                 "principal: {nome: P, comando: cat}\nreserva: {nome: R, comando: echo oi}\n")
    (casa / "mapa.yaml").write_text("projetos:\n  p:\n    - {trabalho: D, principal: X, backup: Y}  # nota\n")
    pasta = casa / "medidas" / "t"
    casos = {"sem --sim não roda nada": "Nada rodou" in med("rodar", "m.yaml").stdout and not pasta.exists()}
    med("rodar", "m.yaml", "--sim")
    pagina = (pasta / "comparar.html").read_text()
    casos["a página não diz quem é A ou B"] = "<h3>A</h3>" in pagina and "principal" not in pagina
    casos["não repete por cima de uma medida"] = med("rodar", "m.yaml", "--sim").returncode != 0
    casos["voto incompleto é recusado"] = med("julgar", "medidas/t", "").returncode != 0
    s = med("julgar", "medidas/t", "1=empate").stdout
    casos["perder link dá com perda"] = "veredito da reserva: com perda" in s
    letra = next(k for k, v in json.loads((pasta / "chave.json").read_text())["1"].items() if v == "principal")
    casos["perder na maioria reprova"] = "reprovado" in med("julgar", "medidas/t", f"1={letra}").stdout
    med("julgar", "medidas/t", "1=empate")
    antes = (casa / "mapa.yaml").read_text()
    med("anotar", "medidas/t", "mapa.yaml", "p", "D")
    casos["anotar sem --sim não muda o mapa"] = (casa / "mapa.yaml").read_text() == antes
    med("anotar", "medidas/t", "mapa.yaml", "p", "D", "--sim")
    casos["anotar com --sim grava o teste"] = "backup: Y, teste: com perda}  # nota" in (casa / "mapa.yaml").read_text()
    return casos


def main():
    casa = Path(tempfile.mkdtemp())
    try:
        (casa / "t.yaml").write_text(MAPA)
        s = roda(casa, str(casa / "t.yaml")).stdout
        linha = lambda t: next(l for l in s.splitlines() if l.startswith(f"| {t} |"))
        casos = {
            "trabalho sem backup é apontado": "sem backup" in linha("A"),
            "troca à mão é apontada": "troca manual" in linha("B"),
            "backup igual ao principal é apontado": "backup igual ao principal" in linha("C"),
            "mesma empresa num mapa escrito à mão é apontada": "mesmo fornecedor" in linha("E"),
            "configuração ausente não derruba o programa": "não encontrado" in linha("D"),
            "sem backup para (Q0) ou segue (Q1)": "| Q0 |" in linha("A") and "| Q1 |" in linha("F"),
            "com backup é Q2 até testar; teste dá Q3 ou Q4": "| Q2 |" in linha("B") and "| Q3 |" in linha("G") and "| Q4 |" in linha("H"),
            "troca à mão não passa de Q3 e backup igual vale como nenhum": "| Q3 |" in linha("I") and "| Q0 |" in linha("C"),
            "conta quantos estão sem backup": "9 trabalhos, 3 sem backup." in s,
            "grava o mapa ao lado do arquivo": (casa / "T.md").exists(),
            "arquivo que não existe dá aviso claro": "Não achei" in roda(casa, "nada.yaml").stderr,
        }
        (casa / ".config/inema").mkdir(parents=True)
        (casa / ".config/inema/modelos.env").write_text(ENV)
        s = roda(casa, str(casa / "t.yaml")).stdout
        casos["mesma empresa na configuração é apontada"] = "mesmo fornecedor" in linha("D")
        casos.update(testa_medir(casa))
    finally:
        shutil.rmtree(casa)
    for nome, ok in casos.items():
        print("ok   " if ok else "FALHA", nome)
    print(f"{sum(casos.values())} de {len(casos)}")
    return 0 if all(casos.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
