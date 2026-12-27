# PLAYBOOK: construir o Equivalências do zero

## 1. O que você vai construir

Um kit que diz quem assume cada trabalho se a sua IA parar, mede se a reserva faz o trabalho e anota o resultado no mapa. São três arquivos de dados e dois programas, na sua máquina.

```text
sua lista (yaml) -> auditar.py -> mapa (.md) com níveis Q0 a Q4
medida.yaml -> medir.py rodar -> página A/B -> você vota -> medir.py julgar -> medir.py anotar -> mapa
```

Os níveis do mapa: Q0 sem reserva (para), Q1 sem reserva (segue sem aquela parte), Q2 reserva não testada, Q3 serve com perda, Q4 aprovada em teste.

Palavras usadas aqui: **principal** é quem faz o trabalho hoje; **reserva** (ou backup) é quem faria no lugar; **às cegas** é votar sem saber qual resposta é de quem.

## 2. Antes de começar

- Python 3.8 ou mais novo e PyYAML. Testado em Linux com Python 3.12.
- `git`.
- Para medir: duas ferramentas de IA que rodem no terminal, lendo o pedido pela entrada e escrevendo a resposta (ex.: `claude -p`, `codex exec -`). Você precisa estar logado nelas.
- Custo: o kit é grátis. Medir gasta o limite do seu plano (2 chamadas por amostra). Em 27/12/2026 nada aqui exige serviço pago além do plano que você já tem.

## 3. A árvore final

```text
equivalencias/
  exemplo.yaml        a lista de trabalhos (modelo para copiar)
  auditar.py          lê a lista e escreve o mapa
  medida.yaml         o que medir: principal, reserva, pedido e amostras
  amostras/           textos curtos usados na medida
  medir.py            roda os dois, recebe o voto e anota no mapa
  teste.py            confere os dois programas sem chamar IA
  medidas/            resultado de cada medida (criada ao rodar)
```

## 4. Passos

### Passo 1: pegar o kit
Objetivo: ter os arquivos. Quem: 🧠 você.

```bash
git clone https://github.com/inematds/equivalencias.git
cd equivalencias
python3 -m venv .venv && . .venv/bin/activate
pip install pyyaml
```

Conferência: `python3 teste.py` → última linha `20 de 20`.

Se preferir escrever os programas, mova `auditar.py` e `medir.py` para outra pasta e use os prompts dos passos 3 e 5. Os dados de exemplo (`exemplo.yaml`, `amostras/`, `teste.py`) vêm do kit, e o `teste.py` pode acusar diferenças num programa reescrito.

### Passo 2: escrever a sua lista
Objetivo: um trabalho por linha. Quem: 🧠 você.

```bash
cp exemplo.yaml meus-trabalhos.yaml
```

Formato de cada linha:

```yaml
projetos:
  loja:
    - {trabalho: Responder clientes, principal: Claude, backup: Codex (à mão)}
```

`backup: nenhum` quando não há. `(à mão)` quando alguém precisa trocar. `segue: true` quando o resto continua sem essa parte.

Conferência: `python3 -c "import yaml; yaml.safe_load(open('meus-trabalhos.yaml'))"` → nenhuma mensagem.

### Passo 3: gerar o mapa
Objetivo: ver o que está sem reserva. Quem: ⚙️ programa.

```bash
python3 auditar.py meus-trabalhos.yaml
```

Arquivo: `auditar.py`. O trecho que dá o nível:

```python
if b == "nenhum" or b == p:
    n = 1 if t.get("segue") else 0
else:
    n = {"com perda": 3, "aprovado": 4}.get(t.get("teste"), 2)
    if "à mão" in b:
        n = min(n, 3)
```

Prompt para construir:

```text
Escreva auditar.py em Python com PyYAML. Entrada: um yaml com projetos, cada um com linhas {trabalho, principal, backup, segue, teste}. Saída: um arquivo Markdown ao lado, com o nome em maiúsculas, uma tabela por projeto (trabalho, principal, backup, nível, atenção) e a contagem sem backup. Níveis: Q0 sem backup (para), Q1 sem backup e segue: true, Q2 com backup não testado, Q3 teste "com perda", Q4 teste "aprovado". Backup "(à mão)" não passa de Q3. Backup igual ao principal vale como nenhum. Campos opcionais: nota (vai na coluna atenção) e, no topo do arquivo, avisos {nome: texto} mostrados ao lado da reserva com esse nome. Apontar quando principal e reserva são do mesmo fornecedor. O programa só classifica.
```

Conferência: `python3 auditar.py exemplo.yaml` → o mapa aparece na tela e `EXEMPLO.md` é gravado.

### Passo 4: preparar a medida
Objetivo: dizer quem comparar e com que textos. Quem: 🧠 você.

Arquivo `medida.yaml`, completo:

```yaml
nome: traducao
principal: {nome: Claude, comando: claude -p}
reserva: {nome: Codex, comando: codex exec --skip-git-repo-check -}
pedido: Traduza para inglês o texto abaixo. Mantenha links e números. Responda só com a tradução.
amostras: [amostras/aviso.txt, amostras/resposta.txt]
```

Troque os comandos, o pedido e as amostras pelos seus. Use textos parecidos com os do trabalho real, sem dado pessoal. A medida roda os comandos no seu terminal: só use comandos que você conhece.

Conferência: `python3 medir.py rodar medida.yaml` → lista o que vai rodar e diz `Nada rodou`.

### Passo 5: rodar
Objetivo: os dois fazem o mesmo trabalho. Quem: 🧠 você manda, ⚙️ o programa chama a IA.

```bash
python3 medir.py rodar medida.yaml --sim
```

Arquivo: `medir.py`. Ele sorteia A e B em cada amostra e guarda em `chave.json` qual é qual.

Prompt para construir:

```text
Escreva medir.py com três comandos. rodar medida.yaml [--sim]: sem --sim só lista; com --sim passa pedido + amostra pela entrada de cada comando (principal e reserva), mede o tempo, confere se links e números continuam, grava comparar.html com A e B sorteados e sem nomes, resultado.json e chave.json, e não sobrescreve uma medida pronta. julgar PASTA "1=A 2=empate": soma os votos; veredito reprovado se a reserva não entrega ou perde na maioria, com perda se perde em alguma ou some link (número sumido só gera aviso), senão aprovado. anotar PASTA mapa.yaml PROJETO "TRABALHO" [--sim]: mostra a linha antes e depois e só grava teste: no mapa com --sim.
```

Conferência: `ls medidas/traducao` → `chave.json  comparar.html  nomes.json  resultado.json`.

### Passo 6: votar e ver o resultado
Objetivo: a qualidade é julgada por você. Quem: 🧠 você.

Abra `medidas/traducao/comparar.html` no navegador, sem abrir `chave.json` nem `resultado.json`. Depois:

```bash
python3 medir.py julgar medidas/traducao "1=A 2=empate"
```

Conferência: a saída termina com `veredito da reserva:` e uma de três palavras: `aprovado`, `com perda` ou `reprovado`.

Se quem votar for outra IA, diga isso ao anotar o resultado: uma IA julgando respostas do próprio fornecedor vale menos que o seu voto. Poucas amostras também: use como pista, não como prova.

### Passo 7: anotar no mapa
Objetivo: o nível passa a refletir o teste. Quem: 🧠 você aprova.

Antes, ajuste nessa linha o `principal` e o `backup` para o par que você mediu.

```bash
python3 medir.py anotar medidas/traducao meus-trabalhos.yaml loja "Traduzir a página"
python3 medir.py anotar medidas/traducao meus-trabalhos.yaml loja "Traduzir a página" --sim
```

Use o nome do projeto e do trabalho como estão na sua lista. A linha precisa ter o mesmo principal e a mesma reserva que você mediu (no exemplo: `principal: Claude, backup: Codex (à mão)`); o programa mostra os dois pares para você conferir. O comando acima supõe uma linha chamada "Traduzir a página": troque pelos seus nomes. O primeiro comando só mostra. O segundo grava. A troca dentro da sua ferramenta continua sendo sua: o kit não mexe nela.

Conferência: `python3 auditar.py meus-trabalhos.yaml` → a linha aparece com Q3 (com perda) ou Q4 (aprovado; troca à mão fica em Q3). Reprovado fica Q2.

## 5. Agendamento

Não há. Rode de novo quando mudar de ferramenta, de modelo ou de plano. Para repetir uma medida, mude o `nome` em `medida.yaml`.

## 6. Quando der errado

| O que aparece | O que fazer |
|---|---|
| `Não achei` e um arquivo | confira o nome; se for a sua lista, copie o `exemplo.yaml` |
| `Não achei "trabalho" em projeto` | use os nomes exatamente como estão na lista |
| `NÃO entregou` | rode o comando sozinho no terminal; veja se está logado e com cota |
| `Já existe uma medida` | mude o `nome` ou apague a pasta |
| `Vote em todas as amostras` | falta um número na frase do voto |
| `não encontrado` no mapa | a linha aponta para configuração que não existe na sua máquina; escreva principal e backup à mão |

## 7. Próximos passos

Adaptar: cada trabalho seu vira um `medida.yaml` (resumir, responder, revisar). Medir em outra máquina ou numa VPS: rode o mesmo kit lá, com os comandos dela.
