#!/usr/bin/env python3
"""Testes do auditar.py numa pasta vazia, sem nenhuma configuração do autor. Uso: python3 teste.py"""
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
"""
ENV = "INEMA_IMAGEM_MOTOR=claude\nINEMA_IMAGEM_MODELO=m1\nINEMA_IMAGEM_RESERVA=claude:m2\n"


def roda(casa, *args):
    return subprocess.run([sys.executable, str(AQUI / "auditar.py"), *args], capture_output=True, text=True,
                          env={**os.environ, "HOME": str(casa)})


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
            "conta quantos estão sem backup": "5 trabalhos, 2 sem backup." in s,
            "grava o mapa ao lado do arquivo": (casa / "T.md").exists(),
            "arquivo que não existe dá aviso claro": "Não achei" in roda(casa, "nada.yaml").stderr,
        }
        (casa / ".config/inema").mkdir(parents=True)
        (casa / ".config/inema/modelos.env").write_text(ENV)
        s = roda(casa, str(casa / "t.yaml")).stdout
        casos["mesma empresa na configuração é apontada"] = "mesmo fornecedor" in linha("D")
    finally:
        shutil.rmtree(casa)
    for nome, ok in casos.items():
        print("ok   " if ok else "FALHA", nome)
    print(f"{sum(casos.values())} de {len(casos)}")
    return 0 if all(casos.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
