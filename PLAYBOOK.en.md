# PLAYBOOK: build Equivalências from scratch

## 1. What you are going to build

A kit that says who takes over each job if your AI stops, measures whether the backup can do the job, and records the result on the map. It is three data files and two programs, on your machine.

```text
your list (yaml) -> auditar.py -> map (.md) with levels Q0 to Q4
medida.yaml -> medir.py rodar -> A/B page -> you vote -> medir.py julgar -> medir.py anotar -> map
```

The map levels: Q0 no backup (stops), Q1 no backup (carries on without that part), Q2 untested backup, Q3 works with some loss, Q4 passed the test.

Words used here: **principal** (primary) is whoever does the job today; **reserva** (or backup) is whoever would do it instead; **blind** means voting without knowing which answer came from whom.

## 2. Before you start

- Python 3.8 or newer and PyYAML. Tested on Linux with Python 3.12.
- `git`.
- To measure: two AI tools that run in the terminal, reading the request from standard input and writing the answer (e.g. `claude -p`, `codex exec -`). You need to be logged in to both.
- Cost: the kit is free. Measuring uses up your plan's limit (2 calls per sample). As of 27/12/2026, nothing here requires a paid service beyond the plan you already have.

## 3. The final tree

```text
equivalencias/
  exemplo.yaml        the list of jobs (template to copy)
  auditar.py          reads the list and writes the map
  medida.yaml         what to measure: primary, backup, request and samples
  amostras/           short texts used in the measurement
  medir.py            runs both, takes the vote and records it on the map
  teste.py            checks both programs without calling any AI
  medidas/            result of each measurement (created on run)
```

## 4. Steps

### Step 1: get the kit
Goal: have the files. Who: 🧠 you.

```bash
git clone https://github.com/inematds/equivalencias.git
cd equivalencias
python3 -m venv .venv && . .venv/bin/activate
pip install pyyaml
```

Check: `python3 teste.py` → last line `20 de 20` (20 of 20).

If you would rather write the programs yourself, move `auditar.py` and `medir.py` to another folder and use the prompts in steps 3 and 5. The example data (`exemplo.yaml`, `amostras/`, `teste.py`) comes from the kit, and `teste.py` may report differences in a rewritten program.

### Step 2: write your list
Goal: one job per line. Who: 🧠 you.

```bash
cp exemplo.yaml meus-trabalhos.yaml
```

Format of each line:

```yaml
projetos:
  loja:
    - {trabalho: Responder clientes, principal: Claude, backup: Codex (à mão)}
```

`backup: nenhum` (none) when there is none. `(à mão)` (by hand) when someone has to make the switch. `segue: true` when the rest carries on without this part.

Check: `python3 -c "import yaml; yaml.safe_load(open('meus-trabalhos.yaml'))"` → no message.

### Step 3: generate the map
Goal: see what has no backup. Who: ⚙️ program.

```bash
python3 auditar.py meus-trabalhos.yaml
```

File: `auditar.py`. The part that assigns the level:

```python
if b == "nenhum" or b == p:
    n = 1 if t.get("segue") else 0
else:
    n = {"com perda": 3, "aprovado": 4}.get(t.get("teste"), 2)
    if "à mão" in b:
        n = min(n, 3)
```

Prompt to build it:

```text
Write auditar.py in Python with PyYAML. Input: a yaml with projetos, each one with lines {trabalho, principal, backup, segue, teste}. Output: a Markdown file next to it, with the name in uppercase, one table per project (job, primary, backup, level, attention) and the count without backup. Levels: Q0 no backup (stops), Q1 no backup and segue: true, Q2 with untested backup, Q3 teste "com perda", Q4 teste "aprovado". A "(à mão)" backup does not go above Q3. A backup equal to the principal counts as nenhum. Optional fields: nota (goes in the attention column) and, at the top of the file, avisos {name: text} shown next to the backup with that name. Point out when principal and backup are from the same vendor. The program only classifies.
```

Check: `python3 auditar.py exemplo.yaml` → the map appears on screen and `EXEMPLO.md` is written.

### Step 4: prepare the measurement
Goal: say who to compare and with which texts. Who: 🧠 you.

File `medida.yaml`, complete:

```yaml
nome: traducao
principal: {nome: Claude, comando: claude -p}
reserva: {nome: Codex, comando: codex exec --skip-git-repo-check -}
pedido: Traduza para inglês o texto abaixo. Mantenha links e números. Responda só com a tradução.
amostras: [amostras/aviso.txt, amostras/resposta.txt]
```

Replace the commands, the request and the samples with your own. Use texts similar to those of the real job, with no personal data. The measurement runs the commands in your terminal: only use commands you know.

Check: `python3 medir.py rodar medida.yaml` → lists what will run and says `Nada rodou` (nothing ran).

### Step 5: run
Goal: both do the same job. Who: 🧠 you give the order, ⚙️ the program calls the AI.

```bash
python3 medir.py rodar medida.yaml --sim
```

File: `medir.py`. It randomly assigns A and B in each sample and saves which is which in `chave.json`.

Prompt to build it:

```text
Write medir.py with three commands. rodar medida.yaml [--sim]: without --sim it only lists; with --sim it passes pedido + sample through the input of each command (principal and reserva), measures the time, checks that links and numbers are still there, writes comparar.html with A and B randomly assigned and without names, resultado.json and chave.json, and does not overwrite a finished measurement. julgar FOLDER "1=A 2=empate": adds up the votes; verdict reprovado if the backup does not deliver or loses in the majority, com perda if it loses in any or a link goes missing (a missing number only raises a warning), otherwise aprovado. anotar FOLDER map.yaml PROJECT "JOB" [--sim]: shows the line before and after and only writes teste: to the map with --sim.
```

Check: `ls medidas/traducao` → `chave.json  comparar.html  nomes.json  resultado.json`.

### Step 6: vote and see the result
Goal: quality is judged by you. Who: 🧠 you.

Open `medidas/traducao/comparar.html` in the browser, without opening `chave.json` or `resultado.json`. Then:

```bash
python3 medir.py julgar medidas/traducao "1=A 2=empate"
```

(`empate` means tie.)

Check: the output ends with `veredito da reserva:` (backup's verdict:) and one of three words: `aprovado` (passed), `com perda` (with loss) or `reprovado` (failed).

If the voter is another AI, say so when recording the result: an AI judging answers from its own vendor is worth less than your vote. The same goes for few samples: treat it as a clue, not as proof.

### Step 7: record it on the map
Goal: the level now reflects the test. Who: 🧠 you approve.

First, set `principal` and `backup` on that line to the pair you measured.

```bash
python3 medir.py anotar medidas/traducao meus-trabalhos.yaml loja "Traduzir a página"
python3 medir.py anotar medidas/traducao meus-trabalhos.yaml loja "Traduzir a página" --sim
```

Use the project and job names as they appear in your list. The line must have the same primary and the same backup you measured (in the example: `principal: Claude, backup: Codex (à mão)`); the program shows both pairs so you can check them. The command above assumes a line called "Traduzir a página": replace it with your own names. The first command only shows. The second writes. Making the switch inside your tool is still up to you: the kit does not touch it.

Check: `python3 auditar.py meus-trabalhos.yaml` → the line appears with Q3 (com perda) or Q4 (aprovado; a manual switch stays at Q3). Reprovado stays at Q2.

## 5. Scheduling

There is none. Run it again when you change tool, model or plan. To repeat a measurement, change the `nome` in `medida.yaml`.

## 6. When things go wrong

| What appears | What to do |
|---|---|
| `Não achei` (not found) and a file | check the name; if it is your list, copy `exemplo.yaml` |
| `Não achei "trabalho" em projeto` (job not found in project) | use the names exactly as they are in the list |
| `NÃO entregou` (did NOT deliver) | run the command on its own in the terminal; check that you are logged in and have quota |
| `Já existe uma medida` (a measurement already exists) | change the `nome` or delete the folder |
| `Vote em todas as amostras` (vote on all samples) | a number is missing from the vote string |
| `não encontrado` (not found) on the map | the line points to a configuration that does not exist on your machine; write principal and backup by hand |

## 7. Next steps

Adapt: each of your jobs becomes a `medida.yaml` (summarize, reply, review). To measure on another machine or on a VPS: run the same kit there, with that machine's commands.
