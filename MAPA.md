# Mapa de principal e backup

Gerado por `auditar.py` em 25/12/2026 22:28. Destino: esta máquina.

## guia

| Trabalho | Principal | Backup | Nível | Atenção |
|---|---|---|---|---|
| Escrever o guia | Claude (sessão) | Codex (à mão) | Q2 | troca manual; Codex sem cota até 31/12 |
| Traduzir EN/ES | Claude Sonnet 5.6, low | nenhum | Q0 | sem backup |
| Revisar | Claude Opus 5.6, low | Codex gpt-6.3-astra, medium | Q2 | Codex sem cota até 31/12 |
| Cenas e imagens sem texto | Codex gpt-6.3-astra | Agnes agnes-image-2.1-flash | Q2 |  |
| Capa do projeto | Codex gpt-6.3-astra | Agnes agnes-image-2.1-flash | Q2 |  |
| Banner com texto | Codex | nenhum | Q0 | sem backup |
| Roteiro do vídeo | Claude (sessão) | Codex (à mão) | Q2 | troca manual; Codex sem cota até 31/12 |
| Crítica do vídeo | Claude Opus 5.6, low | Claude Sonnet 5.6, low | Q2 | mesmo fornecedor e mesma conta |
| Avatar e voz | HeyGen | nenhum | Q1 | sem backup |
| Retomar após a espera | Claude (continua) | nenhum | Q0 | sem backup |
| Publicar o vídeo | YouTube | nenhum | Q0 | sem backup |
| Publicar o guia | GitHub Pages | nenhum | Q0 | sem backup |
| Card no portal | Vercel | nenhum | Q1 | sem backup |
| Tópico | Telegram | nenhum | Q1 | sem backup |
| Capa do tópico | Codex | nenhum | Q0 | sem backup |

15 trabalhos, 9 sem backup.
Níveis: Q0: 6 · Q1: 3 · Q2: 6 · Q3: 0 · Q4: 0.

## r7ex

| Trabalho | Principal | Backup | Nível | Atenção |
|---|---|---|---|---|
| Ficha e roteiro | Claude (sessão ou bot) | Codex (à mão) | Q2 | troca manual; Codex sem cota até 31/12 |
| Crítico do plano | Claude Opus 5.6, medium | Codex gpt-6.2-sol, medium | Q2 | Codex sem cota até 31/12 |
| Avatar e voz | HeyGen | nenhum | Q0 | sem backup |
| Transcrição | Whisper-Local large-v3 | Groq whisper-large-v3-turbo | Q2 |  |
| Capa de abertura | Codex | nenhum | Q0 | sem backup; só o Codex |
| Imagens das partes | Codex gpt-6.3-astra | Agnes agnes-image-2.1-flash | Q2 | cena com texto não usa o backup |
| Revisão visual | Claude Fable 5.2, medium | nenhum | Q0 | sem backup |
| Aprovação no v3 | Telegram | nenhum | Q0 | sem backup |
| Publicar | YouTube (fila do x3) | nenhum | Q0 | sem backup |

9 trabalhos, 5 sem backup.
Níveis: Q0: 5 · Q1: 0 · Q2: 4 · Q3: 0 · Q4: 0.

## refazvideo

| Trabalho | Principal | Backup | Nível | Atenção |
|---|---|---|---|---|
| Baixar o vídeo | inemavox (yt-dlp) | nenhum | Q0 | sem backup |
| Transcrição | Whisper-Local large-v3 | Groq whisper-large-v3-turbo | Q2 |  |
| Checar fatos e roteiro | Claude (sessão ou bot) | Codex (à mão) | Q2 | troca manual; Codex sem cota até 31/12 |
| Crítica da chamada | Claude Opus 5.6, low | Claude Sonnet 5.6, low | Q2 | mesmo fornecedor e mesma conta |
| Imagens do visual | Codex gpt-6.3-astra | Agnes agnes-image-2.1-flash | Q2 |  |
| Avatar e voz | HeyGen | nenhum | Q0 | sem backup |
| Revisar | Claude Opus 5.6, low | Codex gpt-6.3-astra, medium | Q2 | Codex sem cota até 31/12 |
| Publicar | YouTube (fila do x3) | nenhum | Q0 | sem backup |
| Vídeo vira projeto | Claude (vigia refazvideo-projeto) | nenhum | Q0 | sem backup; não conferido no código |

9 trabalhos, 4 sem backup.
Níveis: Q0: 4 · Q1: 0 · Q2: 5 · Q3: 0 · Q4: 0.

## O que cada nível quer dizer

| Nível | Quer dizer | O que acontece |
|---|---|---|
| Q0 | sem backup | para e avisa |
| Q1 | sem backup | continua sem aquela parte, que fica pendente |
| Q2 | tem backup, não testado | não entra sozinho |
| Q3 | o backup serve, com perda | entra e avisa |
| Q4 | backup aprovado em teste | entra sozinho |

O mapa só classifica: ele não troca nada sozinho.
