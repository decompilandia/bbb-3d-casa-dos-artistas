# Relatório de tradução — `FUN_10086cfa`

## Nome provável
`bbSeekFile` / rotina de posicionamento em arquivo (inferência).

## Assinatura observada
```c
int FUN_10086cfa(undefined4 param_1, int param_2)
```

## Parâmetros (inferência)
- `param_1`: handle/objeto de arquivo ou stream Blitz3D.
- `param_2`: posição alvo desejada no arquivo/stream.

## Retorno
- `0`: operação concluída com sucesso (inferência).
- `-1`: erro (inferência).

## Passo a passo
1. Chama `FUN_10084310()`, provável lock/inicialização de contexto (inferência).
2. Executa `FUN_1007fae7()` duas vezes; se alguma retornar `-1`, define resultado como `-1`.
3. Calcula a diferença entre a posição alvo e a posição atual:
   ```c
   param_2 = param_2 - posicao_atual;
   ```
4. Se a diferença for `0`, não há deslocamento a fazer.
5. Se a diferença for negativa (alvo antes da posição atual):
   - chama `FUN_1007fae7()` novamente;
   - chama `FUN_1008597f()` com `param_1`;
   - chama a função importada apontada por `DAT_100d120c`;
   - se o resultado for zero, considera falha e define resultado `-1`;
   - em caso de falha, define erro Blitz `0xd` via `FUN_1007ab41()` e armazena o erro do sistema obtido por `DAT_100d1188()` em `FUN_1007ab4a()`.
6. Se a diferença for positiva (alvo depois da posição atual):
   - zera buffer local `local_1008` de `0x1000` bytes com `_memset`;
   - chama `FUN_10087050()` com valores associados a `0x8000` e `param_1`;
   - em loop, chama `FUN_1007f61f()` para consumir blocos;
   - se retornar `-1`, verifica se o erro do sistema é `5`; nesse caso define erro Blitz `0xd`;
   - interrompe com resultado `-1`;
   - subtrai a quantidade lida de `param_2`;
   - repete enquanto `param_2 > 0`;
   - chama `FUN_10087050()` novamente para finalização (inferência).
7. Chama `FUN_1007fae7()` ao final.
8. Retorna `iVar5`.

## Globais / estruturas / offsets relevantes
- `DAT_100d120c`: ponteiro para função importada usada no seek físico (inferência: `SetFilePointer` ou equivalente).
- `DAT_100d1188`: ponteiro para função importada usada para obter erro do sistema (inferência: `GetLastError`).
- `FUN_1007ab41()`: retorna ponteiro para código de erro Blitz (inferência).
- `FUN_1007ab4a()`: retorna ponteiro para `errno`/erro C (inferência).
- `FUN_1007fae7()`: verificação/posição atual do arquivo (inferência).
- `FUN_10084310()`: lock ou inicialização (inferência).
- `FUN_1008597f()`: preparação/flush/seek auxiliar (inferência).
- `FUN_10087050()`: operação de buffer/flush (inferência).
- `FUN_1007f61f()`: leitura de bloco (inferência).
- `local_1008[4064]`: buffer temporário de `0x1000` bytes.

## Chamadas importantes
- `FUN_10084310`
- `FUN_1007fae7`
- `FUN_1008597f`
- `DAT_100d120c` (função importada)
- `DAT_100d1188` (função importada)
- `FUN_1007ab41`
- `FUN_1007ab4a`
- `_memset`
- `FUN_10087050`
- `FUN_1007f61f`

## Pseudocódigo limpo
```c
int bbSeekFile(void *file, int targetPos) // nome inferido
{
    int result = 0;
    int currentPos;
    int delta;

    lock_or_init(); // FUN_10084310, inferência

    currentPos = get_file_state_or_pos(); // FUN_1007fae7, inferência
    if (currentPos == -1) {
        result = -1;
    } else {
        currentPos = get_file_state_or_pos(); // FUN_1007fae7, inferência
        if (currentPos == -1) {
            result = -1;
        } else {
            delta = targetPos - currentPos;

            if (delta < 1) {
                if (delta < 0) {
                    // seek físico para trás
                    prepare_or_flush(file); // FUN_1008597f, inferência
                    int ok = imported_seek(); // DAT_100d120c, inferência
                    result = (ok != 0) ? 0 : -1;

                    if (result == -1) {
                        int *blitzErr = get_blitz_errno(); // FUN_1007ab41
                        *blitzErr = 0x0D;

                        int sysErr = get_last_error(); // DAT_100d1188
                        int *cErrno = get_c_errno(); // FUN_1007ab4a
                        *cErrno = sysErr;
                    }
                }
            } else {
                char buffer[0x1000];
                memset(buffer, 0, 0x1000);

                prepare_buffer_or_flush(file, 0x8000); // FUN_10087050, inferência

                while (delta > 0) {
                    int read = read_block(); // FUN_1007f61f, inferência
                    if (read == -1) {
                        int *cErrno = get_c_errno(); // FUN_1007ab4a
                        if (*cErrno == 5) {
                            int *blitzErr = get_blitz_errno(); // FUN_1007ab41
                            *blitzErr = 0x0D;
                        }
                        result = -1;
                        break;
                    }
                    delta -= read;
                }

                finalize_buffer_or_flush(); // FUN_10087050, inferência
            }

            finalize_or_update_pos(); // FUN_1007fae7, inferência
        }
    }

    return result;
}
```