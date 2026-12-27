# Equivalências

[![Equivalências: who takes over if your AI stops](guia/assets/banner-en.jpg)](https://inematds.github.io/equivalencias/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

The AI that does your work can stop today: you hit the usage limit, or the service goes down. Equivalências builds a map with one line per job: who does it (primary), who takes over (backup) and what needs attention, such as a job with no one to take it over. It is for people who use AI every week and depend on it. The kit builds the map, measures the backup with a blind vote and records the result on the map, only with your yes.

🛠 **Build from scratch:** [PLAYBOOK.en.md](PLAYBOOK.en.md)

## 📖 User guide

Complete guide, in plain language: **https://inematds.github.io/equivalencias/guia/en/**

## Ask your AI

Open Claude Code or Codex in a folder of yours and paste:

```text
Read the repository https://github.com/inematds/equivalencias (README.md, exemplo.yaml and auditar.py) and explain to me in plain language what it does. Do not install or change anything before I say yes. Once I say yes: download the kit, run the tests, ask me which jobs I do with AI, which tool I use for each one and who would take over. Copy exemplo.yaml to meus-trabalhos.yaml, fill it in and show me the map. Only suggest backups if I want you to, and wait for me to approve each one. Do not say a backup works if it has not been tested.
```

## How much it costs

The kit is free and runs on your computer. Building the map does not use AI. Measuring the backup calls your AIs (2 calls per sample) and uses up the limit of the plan you already have, as does the optional conversation.

## What's in the kit

This kit is for knowing who takes over each job if the AI that does it stops.

- **`auditar.py`**: reads the list, writes the map and counts how many jobs have no backup.
- **`exemplo.yaml`** and **`EXEMPLO.md`**: the list for a made-up store, for you to copy, and the map that comes out of it.
- **`mapa.yaml`** and **`MAPA.md`**: our real map, with three INEMA projects (guia, r7ex and refazvideo).
- **`FLUXO.md`**: the path in 5 steps.
- **`medir.py`**, **`medida.yaml`** and **`amostras/`**: measure the primary against the backup, with a blind vote.
- **`teste.py`**: twenty checks of the programs, without calling AI.

---

## Technical installation

Requires Python 3.8 or newer and PyYAML. Tested on Linux with Python 3.12.

```bash
git clone https://github.com/inematds/equivalencias.git
cd equivalencias
python3 -m venv .venv && . .venv/bin/activate
pip install pyyaml
python3 teste.py                       # expected: 20 de 20 (20 of 20)
cp exemplo.yaml meus-trabalhos.yaml    # replace with your own jobs
python3 auditar.py meus-trabalhos.yaml # writes MEUS-TRABALHOS.md
```

Each line of the list has `trabalho`, `principal`, `backup` (`nenhum` if there is none; `(à mão)` (by hand) if someone has to make the switch) and, if you want, `nota`.

For the levels, a line accepts two more fields: `segue: true` (no backup, but the rest carries on: Q1) and `teste: com perda` (with loss) (Q3) or `teste: aprovado` (approved) (Q4), only after testing the backup. A switch made by hand does not go above Q3.

`mapa.yaml` is ours: instead of names, some lines point to the configuration of our machine (`env` and `ia`). Run on another computer, those lines come out as "não encontrado" (not found). Use `exemplo.yaml` as your starting point.

To measure the backup:

```bash
python3 medir.py rodar medida.yaml          # shows what will run
python3 medir.py rodar medida.yaml --sim    # runs and writes the A/B page
python3 medir.py julgar medidas/traducao "1=A 2=empate"
python3 medir.py anotar medidas/traducao meus-trabalhos.yaml loja "Trabalho"   # replace "loja" and "Trabalho" with the names in your list; with --sim, it writes
```

The programs print their messages and the maps in Portuguese.

The map covers only what is on the list. A forgotten job does not show up.

## The levels

The map gives each line a level. It only classifies: it does not switch or block anything. A switch that is already configured in your tool keeps happening, whatever the level.

| Level | Meaning | What happens |
|---|---|---|
| Q0 | no backup | stops and warns |
| Q1 | no backup | carries on without that part, which stays pending |
| Q2 | has a backup, not tested | does not step in on its own |
| Q3 | the backup will do, with some loss | steps in and warns |
| Q4 | backup approved in testing | steps in on its own |

## The process, start to finish

| # | Step | Command | Who |
|---|---|---|---|
| 1 | Map primary and backup | `python3 auditar.py meus-trabalhos.yaml` | ⚙️ program, no AI |
| 2 | Suggest backups (optional) | request above | 🧠 session with the AI |
| 3 | Discuss and approve each suggestion | — | 🧠 the owner decides |
| 4 | Measure the approved ones: whether it delivered, links and numbers, time; quality by blind vote (money cost is not measured) | `python3 medir.py rodar medida.yaml --sim` and `julgar` | ⚙️ program calls the AI · 🧠 the owner judges |
| 5 | Record the result on the map, only after the yes; making the switch in the tool is up to you | `python3 medir.py anotar … --sim` | 🧠 |

Advanced, later on: when measuring, choose the destination (this machine or another one, such as a VPS) and adjust for it.
