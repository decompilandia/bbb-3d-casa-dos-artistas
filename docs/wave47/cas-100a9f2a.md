# Relatório de tradução — `FUN_100a9f2a`

## Nome provável
`bbSeekFile` / `SeekFile` — busca/posicionamento em arquivo (inferência).

## Assinatura inferida
```c
int SeekFile(void *file, int targetPos);
```
- `file` (`param_1`): handle/objeto de arquivo (inferência).
- `targetPos` (`param_2`): posição absoluta desejada no arquivo (inferência).
- Retorno: `0` em sucesso, `-1` em falha (inferência).

## Passo a passo
1. Inicializa o estado/rotina auxiliar com `FUN_100a7530()`.
2. Obtém a posição atual do arquivo duas vezes via `FUN_100a402a()`; se alguma chamada retornar `-1`, falha imediatamente.
3. Converte `targetPos` em deslocamento relativo: `targetPos -= posiçãoAtual`.
4. Se o deslocamento for menor que `1`:
   - Se for negativo (alvo antes da posição atual), tenta reposicionar para trás:
     - chama `FUN_100a402a()`;
     - chama `FUN_100a8b79(file)`;
     - chama o ponteiro de função `DAT_10100228`;
     - define sucesso/falha conforme o retorno desse ponteiro;
     - em falha, registra erro `0xd` e o código de erro do sistema via `DAT_10100188`.
   - Se for zero, não faz nada e considera sucesso.
5. Se o deslocamento for positivo (alvo à frente), avança descartando bytes:
   - zera buffer local de `0x1000` bytes;
   - chama `FUN_100aa280(...)` para preparar/ler dados;
   - em loop, chama `FUN_100a3b62()` para obter quantidade lida;
   - se retornar `-1`, verifica erro global `5`; se for esse caso, registra erro `0xd`, marca falha e sai;
   - subtrai a quantidade lida do deslocamento restante;
   - repete enquanto ainda houver bytes a avançar.
   - chama `FUN_100aa280(...)` novamente ao final.
6. Chama `FUN_100a402a()` ao final.
7. Retorna `0` em sucesso ou `-1` em falha.

## Globais, estruturas e offsets relevantes
- Buffer local: `local_1008[4064]` (tamanho usado `0x1000`).
- Ponteiro de função global: `DAT_10100228` (inferência: operação de baixo nível de arquivo/posicionamento).
- Ponteiro de função global: `DAT_10100188` (inferência: obtenção do último erro do sistema).
- Acessores de erro:
  - `FUN_1009dd1d()` retorna ponteiro para código de erro interno; recebe `0xd`.
  - `FUN_1009dd26()` retorna ponteiro para código de erro do sistema; recebe retorno de `DAT_10100188`.
- Não há offsets explícitos de estrutura no trecho fornecido; apenas buffer local e ponteiros globais (inferência).

## Chamadas importantes
- `FUN_100a7530()` — inicialização/estado auxiliar (inferência).
- `FUN_100a402a()` — provável posição atual do arquivo (inferência).
- `FUN_100a8b79(file)` — provável seleção/preparação do arquivo para operação de baixo nível (inferência).
- `DAT_10100228()` — operação de baixo nível; sucesso se retorno diferente de zero (inferência).
- `FUN_100aa280(...)` — preparação/leitura em blocos (inferência).
- `FUN_100a3b62()` — leitura de bloco; retorna quantidade lida ou `-1` (inferência).
- `FUN_1009dd1d()` / `FUN_1009dd26()` — acesso a variáveis de erro.
- `DAT_10100188()` — provável `GetLastError` ou equivalente (inferência).

## Pseudocódigo limpo
```c
int SeekFile(void *file, int targetPos)
{
    int result = 0;
    int currentPos;
    int remaining;
    int readCount;
    char buffer[0x1000];

    FUN_100a7530();

    currentPos = FUN_100a402a();
    if (currentPos == -1) {
        result = -1;
    } else {
        currentPos = FUN_100a402a();
        if (currentPos == -1) {
            result = -1;
        } else {
            remaining = targetPos - currentPos;

            if (remaining < 1) {
                if (remaining < 0) {
                    FUN_100a402a();
                    FUN_100a8b79(file);

                    if ((*DAT_10100228)() != 0) {
                        result = 0;
                    } else {
                        result = -1;
                        if (result == -1) {
                            int *errCode = FUN_1009dd1d();
                            *errCode = 0x0D;

                            unsigned int osErr = (*DAT_10100188)();
                            int *osErrPtr = FUN_1009dd26();
                            *osErrPtr = osErr;
                        }
                    }
                }
                /* remaining == 0: sucesso, result permanece 0 */
            } else {
                memset(buffer, 0, 0x1000);
                FUN_100aa280(0x8000, file); /* inferência de argumentos/ordem */

                do {
                    readCount = FUN_100a3b62();
                    if (readCount == -1) {
                        int *errState = FUN_1009dd26();
                        if (*errState == 5) {
                            int *errCode = FUN_1009dd1d();
                            *errCode = 0x0D;
                        }
                        result = -1;
                        break;
                    }

                    remaining -= readCount;
                } while (remaining > 0);

                FUN_100aa280(); /* inferência: finalização/flush */
            }

            FUN_100a402a();
        }
    }

    return result;
}
```