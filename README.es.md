# Equivalências

[![Equivalências: quién toma el relevo si tu IA se detiene](guia/assets/banner-es.jpg)](https://inematds.github.io/equivalencias/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## Qué es

La IA que hace tu trabajo puede detenerse hoy: se acaba el límite, se cae el servicio. Equivalências arma un mapa con una línea por trabajo: quién lo hace (principal), quién toma su lugar (backup) y qué merece atención, como un trabajo sin nadie que lo asuma. Es para quien usa IA todas las semanas y depende de ella. El kit hace el mapa, mide la reserva con un voto a ciegas y anota el resultado en el mapa, solo con tu sí.

🛠 **Construir desde cero:** [PLAYBOOK.es.md](PLAYBOOK.es.md)

## 📖 Guía de uso

Guía completa, en lenguaje sencillo: **https://inematds.github.io/equivalencias/guia/es/**

## Pídele a tu IA

Abre Claude Code o Codex en una carpeta tuya y pega:

```text
Lee el repositorio https://github.com/inematds/equivalencias (README.md, exemplo.yaml y auditar.py) y explícame en lenguaje sencillo qué hace. No instales ni cambies nada antes de mi sí. Con mi sí: descarga el kit, ejecuta las pruebas, pregúntame qué trabajos hago con IA, qué herramienta uso en cada uno y quién tomaría el relevo. Copia exemplo.yaml a meus-trabalhos.yaml, complétalo y muéstrame el mapa. Solo sugiere backups si yo quiero, y espera a que apruebe cada uno. No digas que un backup funciona sin que se haya probado.
```

## Cuánto cuesta

El kit es gratis y se ejecuta en tu computadora. Hacer el mapa no usa IA. Medir la reserva llama a tus IA (2 llamadas por muestra) y gasta el límite del plan que ya tienes, igual que la conversación opcional.

## Qué incluye el kit

Este kit sirve para que sepas quién asume cada trabajo si la IA que lo hace se detiene.

- **`auditar.py`**: lee la lista, escribe el mapa y cuenta cuántos trabajos están sin backup.
- **`exemplo.yaml`** y **`EXEMPLO.md`**: la lista de una tienda inventada, para copiar, y el mapa que sale de ella.
- **`mapa.yaml`** y **`MAPA.md`**: nuestro mapa real, con tres proyectos de INEMA (guia, r7ex y refazvideo).
- **`FLUXO.md`**: el camino en 5 pasos.
- **`medir.py`**, **`medida.yaml`** y **`amostras/`**: miden el principal contra la reserva, con voto a ciegas.
- **`teste.py`**: veinte comprobaciones de los programas, sin llamar a la IA.

---

## Instalación técnica

Necesita Python 3.8 o más reciente y PyYAML. Probado en Linux con Python 3.12.

```bash
git clone https://github.com/inematds/equivalencias.git
cd equivalencias
python3 -m venv .venv && . .venv/bin/activate
pip install pyyaml
python3 teste.py                       # esperado: 20 de 20
cp exemplo.yaml meus-trabalhos.yaml    # cámbialos por tus trabajos
python3 auditar.py meus-trabalhos.yaml # graba MEUS-TRABALHOS.md
```

Cada línea de la lista tiene `trabalho`, `principal`, `backup` (`nenhum` (ninguno) si no lo hay; `(à mão)` (a mano) si alguien tiene que hacer el cambio) y, si quieres, `nota`.

Para los niveles, la línea acepta dos campos más: `segue: true` (sin backup, pero el resto sigue: Q1) y `teste: com perda` (con pérdida) (Q3) o `teste: aprovado` (aprobado) (Q4), solo después de probar el backup. El cambio a mano no pasa de Q3.

El `mapa.yaml` es el nuestro: en lugar de nombres, algunas líneas apuntan a la configuración de nuestra máquina (`env` e `ia`). Si se ejecuta en otra computadora, esas líneas salen como "não encontrado" (no encontrado). Usa `exemplo.yaml` como punto de partida.

Para medir la reserva:

```bash
python3 medir.py rodar medida.yaml          # muestra lo que se va a ejecutar
python3 medir.py rodar medida.yaml --sim    # ejecuta y graba la página A/B
python3 medir.py julgar medidas/traducao "1=A 2=empate"
python3 medir.py anotar medidas/traducao meus-trabalhos.yaml loja "Trabalho"   # cambia "loja" y "Trabalho" por los nombres de tu lista; con --sim, guarda
```

Los programas muestran sus mensajes y los mapas en portugués.

El mapa cubre solo lo que está en la lista. Un trabajo olvidado no aparece.

## Los niveles

El mapa le da un nivel a cada línea. Solo clasifica: no cambia ni bloquea nada. Un cambio que ya está configurado en tu herramienta sigue ocurriendo, sea cual sea el nivel.

| Nivel | Quiere decir | Qué pasa |
|---|---|---|
| Q0 | sin backup | se detiene y avisa |
| Q1 | sin backup | continúa sin esa parte, que queda pendiente |
| Q2 | tiene backup, no probado | no entra solo |
| Q3 | el backup sirve, con pérdida | entra y avisa |
| Q4 | backup aprobado en la prueba | entra solo |

## El proceso, de principio a fin

| # | Paso | Comando | Quién |
|---|---|---|---|
| 1 | Mapear principal y backup | `python3 auditar.py meus-trabalhos.yaml` | ⚙️ programa, sin IA |
| 2 | Sugerir backups (opcional) | petición de arriba | 🧠 sesión con la IA |
| 3 | Conversar y aprobar cada sugerencia | — | 🧠 el dueño decide |
| 4 | Medir los aprobados: entregó, links y números, tiempo; calidad en el voto a ciegas (el costo en dinero no se mide) | `python3 medir.py rodar medida.yaml --sim` y `julgar` | ⚙️ el programa llama a la IA · 🧠 el dueño juzga |
| 5 | Anotar el resultado en el mapa, solo después del sí; el cambio en la herramienta es tuyo | `python3 medir.py anotar … --sim` | 🧠 |

Avanzado, después: al momento de medir, elegir el destino (esta máquina u otra, como una VPS) y ajustar para él.
