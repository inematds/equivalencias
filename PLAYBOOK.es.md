# PLAYBOOK: construir Equivalências desde cero

## 1. Qué vas a construir

Un kit que dice quién asume cada trabajo si tu IA se detiene, mide si la reserva hace el trabajo y anota el resultado en el mapa. Son tres archivos de datos y dos programas, en tu máquina.

```text
tu lista (yaml) -> auditar.py -> mapa (.md) con niveles Q0 a Q4
medida.yaml -> medir.py rodar -> página A/B -> tú votas -> medir.py julgar -> medir.py anotar -> mapa
```

Los niveles del mapa: Q0 sin reserva (se detiene), Q1 sin reserva (sigue sin esa parte), Q2 reserva no probada, Q3 sirve con pérdida, Q4 aprobada en prueba.

Palabras usadas aquí: **principal** es quien hace el trabajo hoy; **reserva** (o backup) es quien lo haría en su lugar; **a ciegas** es votar sin saber qué respuesta es de quién.

## 2. Antes de empezar

- Python 3.8 o más reciente y PyYAML. Probado en Linux con Python 3.12.
- `git`.
- Para medir: dos herramientas de IA que se ejecuten en la terminal, leyendo el pedido por la entrada y escribiendo la respuesta (ej.: `claude -p`, `codex exec -`). Necesitas haber iniciado sesión en ellas.
- Costo: el kit es gratis. Medir consume el límite de tu plan (2 llamadas por muestra). Al 27/12/2026 nada de esto exige un servicio pago además del plan que ya tienes.

## 3. El árbol final

```text
equivalencias/
  exemplo.yaml        la lista de trabajos (modelo para copiar)
  auditar.py          lee la lista y escribe el mapa
  medida.yaml         qué medir: principal, reserva, pedido y muestras
  amostras/           textos cortos usados en la medida
  medir.py            ejecuta los dos, recibe el voto y anota en el mapa
  teste.py            comprueba los dos programas sin llamar a la IA
  medidas/            resultado de cada medida (se crea al ejecutar)
```

## 4. Pasos

### Paso 1: obtener el kit
Objetivo: tener los archivos. Quién: 🧠 tú.

```bash
git clone https://github.com/inematds/equivalencias.git
cd equivalencias
python3 -m venv .venv && . .venv/bin/activate
pip install pyyaml
```

Comprobación: `python3 teste.py` → última línea `20 de 20`.

Si prefieres escribir los programas, mueve `auditar.py` y `medir.py` a otra carpeta y usa los prompts de los pasos 3 y 5. Los datos de ejemplo (`exemplo.yaml`, `amostras/`, `teste.py`) vienen del kit, y `teste.py` puede señalar diferencias en un programa reescrito.

### Paso 2: escribir tu lista
Objetivo: un trabajo por línea. Quién: 🧠 tú.

```bash
cp exemplo.yaml meus-trabalhos.yaml
```

Formato de cada línea:

```yaml
projetos:
  loja:
    - {trabalho: Responder clientes, principal: Claude, backup: Codex (à mão)}
```

`backup: nenhum` cuando no hay. `(à mão)` cuando alguien tiene que hacer el cambio. `segue: true` cuando el resto continúa sin esa parte.

Comprobación: `python3 -c "import yaml; yaml.safe_load(open('meus-trabalhos.yaml'))"` → ningún mensaje.

### Paso 3: generar el mapa
Objetivo: ver qué está sin reserva. Quién: ⚙️ programa.

```bash
python3 auditar.py meus-trabalhos.yaml
```

Archivo: `auditar.py`. El fragmento que asigna el nivel:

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
Escribe auditar.py en Python con PyYAML. Entrada: un yaml con projetos, cada uno con líneas {trabalho, principal, backup, segue, teste}. Salida: un archivo Markdown al lado, con el nombre en mayúsculas, una tabla por proyecto (trabalho, principal, backup, nível, atenção) y el recuento sin backup. Niveles: Q0 sin backup (se detiene), Q1 sin backup y segue: true, Q2 con backup no probado, Q3 teste "com perda", Q4 teste "aprovado". Backup "(à mão)" no pasa de Q3. Backup igual al principal vale como nenhum. Campos opcionales: nota (va en la columna atenção) y, al inicio del archivo, avisos {nome: texto} mostrados junto a la reserva con ese nombre. Señalar cuando principal y reserva son del mismo proveedor. El programa solo clasifica.
```

Comprobación: `python3 auditar.py exemplo.yaml` → el mapa aparece en la pantalla y se graba `EXEMPLO.md`.

### Paso 4: preparar la medida
Objetivo: decir a quién comparar y con qué textos. Quién: 🧠 tú.

Archivo `medida.yaml`, completo:

```yaml
nome: traducao
principal: {nome: Claude, comando: claude -p}
reserva: {nome: Codex, comando: codex exec --skip-git-repo-check -}
pedido: Traduza para inglês o texto abaixo. Mantenha links e números. Responda só com a tradução.
amostras: [amostras/aviso.txt, amostras/resposta.txt]
```

Cambia los comandos, el pedido y las muestras por los tuyos. Usa textos parecidos a los del trabajo real, sin datos personales. La medida ejecuta los comandos en tu terminal: usa solo comandos que conozcas.

Comprobación: `python3 medir.py rodar medida.yaml` → lista lo que va a ejecutar y dice `Nada rodou` (no se ejecutó nada).

### Paso 5: ejecutar
Objetivo: los dos hacen el mismo trabajo. Quién: 🧠 tú das la orden, ⚙️ el programa llama a la IA.

```bash
python3 medir.py rodar medida.yaml --sim
```

Archivo: `medir.py`. Sortea A y B en cada muestra y guarda en `chave.json` cuál es cuál.

Prompt para construir:

```text
Escribe medir.py con tres comandos. rodar medida.yaml [--sim]: sin --sim solo lista; con --sim pasa pedido + muestra por la entrada de cada comando (principal y reserva), mide el tiempo, comprueba que los links y números se conserven, graba comparar.html con A y B sorteados y sin nombres, resultado.json y chave.json, y no sobrescribe una medida ya hecha. julgar PASTA "1=A 2=empate": suma los votos; veredito reprovado si la reserva no entrega o pierde en la mayoría, com perda si pierde en alguna o falta algún link (un número desaparecido solo genera un aviso), de lo contrario aprovado. anotar PASTA mapa.yaml PROJETO "TRABALHO" [--sim]: muestra la línea antes y después y solo graba teste: en el mapa con --sim.
```

Comprobación: `ls medidas/traducao` → `chave.json  comparar.html  nomes.json  resultado.json`.

### Paso 6: votar y ver el resultado
Objetivo: la calidad la juzgas tú. Quién: 🧠 tú.

Abre `medidas/traducao/comparar.html` en el navegador, sin abrir `chave.json` ni `resultado.json`. Después:

```bash
python3 medir.py julgar medidas/traducao "1=A 2=empate"
```

Comprobación: la salida termina con `veredito da reserva:` (veredicto de la reserva) y una de tres palabras: `aprovado` (aprobado), `com perda` (con pérdida) o `reprovado` (reprobado).

Si quien vota es otra IA, dilo al anotar el resultado: una IA que juzga respuestas de su propio proveedor vale menos que tu voto. Pocas muestras también: úsalo como pista, no como prueba.

### Paso 7: anotar en el mapa
Objetivo: que el nivel pase a reflejar la prueba. Quién: 🧠 tú apruebas.

Antes, ajusta en esa línea `principal` y `backup` al par que mediste.

```bash
python3 medir.py anotar medidas/traducao meus-trabalhos.yaml loja "Traduzir a página"
python3 medir.py anotar medidas/traducao meus-trabalhos.yaml loja "Traduzir a página" --sim
```

Usa el nombre del proyecto y del trabajo tal como están en tu lista. La línea debe tener el mismo principal y la misma reserva que mediste (en el ejemplo: `principal: Claude, backup: Codex (à mão)`); el programa muestra los dos pares para que los compruebes. El comando de arriba supone una línea llamada "Traduzir a página": cámbialo por tus nombres. El primer comando solo muestra. El segundo graba. El cambio dentro de tu herramienta sigue siendo cosa tuya: el kit no la toca.

Comprobación: `python3 auditar.py meus-trabalhos.yaml` → la línea aparece con Q3 (con pérdida) o Q4 (aprobado; el cambio a mano se queda en Q3). Reprobado se queda en Q2.

## 5. Programación automática

No hay. Ejecútalo de nuevo cuando cambies de herramienta, de modelo o de plan. Para repetir una medida, cambia el `nome` en `medida.yaml`.

## 6. Cuando algo falle

| Lo que aparece | Qué hacer |
|---|---|
| `Não achei` (no encontré) y un archivo | revisa el nombre; si es tu lista, copia `exemplo.yaml` |
| `Não achei "trabalho" em projeto` (no encontré "trabajo" en proyecto) | usa los nombres exactamente como están en la lista |
| `NÃO entregou` (NO entregó) | ejecuta el comando solo en la terminal; comprueba que hayas iniciado sesión y tengas cuota |
| `Já existe uma medida` (ya existe una medida) | cambia el `nome` o borra la carpeta |
| `Vote em todas as amostras` (vota en todas las muestras) | falta un número en la frase del voto |
| `não encontrado` (no encontrado) en el mapa | la línea apunta a una configuración que no existe en tu máquina; escribe principal y backup a mano |

## 7. Próximos pasos

Adaptar: cada trabajo tuyo se convierte en un `medida.yaml` (resumir, responder, revisar). Medir en otra máquina o en un VPS: ejecuta allí el mismo kit, con sus comandos.
