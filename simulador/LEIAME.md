# Simulador de equilíbrio — Min Kriger

Corre milhares de guerras de clã com o **código verdadeiro do jogo** (lido de `jogo.html`), por isso os resultados seguem sempre as regras publicadas.

## Como usar
1. Instalar o Node.js (nodejs.org), uma vez.
2. Nesta pasta, uma vez: `npm install`
3. O simulador lê o `index.html` da pasta acima (o jogo do repositório).
4. Correr, por exemplo:

```
node simular.js
node simular.js --nivel 90 --qual lendario --forja 8
node simular.js --nivel 200 --krigers 1-5 --guerras 500
node simular.js --deus Thor --krigers 1-12
node simular.js --perfil forca --extra 300 --csv resultados.csv
```

## Opções
| Opção | O que faz | Por omissão |
|---|---|---|
| `--nivel N` | nível de cada kriger | 160 |
| `--qual` | `mitico` (Valquíria) ou `lendario` (Lobo de Sangue) | mitico |
| `--forja F` | forja de cada peça (0 a 10) | 10 |
| `--runas R` | nível das 2 runas de cada peça (0 = sem runas) | 5 |
| `--perfil` | pontos: `equilibrado`, `forca`, `vigor`, `destreza` | equilibrado |
| `--extra X` | pontos de atributo extra | 0 |
| `--krigers A-B` | de quantos a quantos krigers vão à guerra | 1-15 |
| `--guerras G` | guerras simuladas por caso | 200 |
| `--deus NOME` | só esse adversário | todos |
| `--alvo P` | % de vitórias para contar como "vence" | 75 |
| `--csv F` | guarda também em CSV | — |

A tabela mostra, para cada adversário, a percentagem de vitórias com 1, 2, 3… krigers, e quantos krigers são precisos para chegar ao alvo.
