# Relatório de `FUN_100d4be1`

## Nome provável (inferência)
`ParsearOuCarregarSetor` / `CarregarDadosDeSala` — função que lê um bloco de 0x800 bytes, valida um cabeçalho e constrói uma lista de entradas em uma estrutura associada a `param_1`.

## Parâmetros
- `param_1` (`uint` usado como ponteiro): ponteiro base para a estrutura/objeto de destino. É salvo em `iVar3` e usado como base para todos os offsets.

## Retorno
- `1` em caso de sucesso.
- `0` (valor mascarado) em caso de falha de leitura/validação.

## Passo a passo
1. Se `param_1 == 0`, retorna `0`.
2. Zera um buffer de pilha de 0x800 bytes começando em `&local_830`.
3. Zera 0x3EC bytes a partir de `param_1 + 100` (área de contagem/lista).
4. Monta um cabeçalho de 10 bytes em `local_18..local_f`:
   - `local_18 = 0x43`, `local_16 = 2`, `local_12 = 1`, `local_11 = 8`, demais zerados.
5. Chama `FUN_100d485f(param_1, 8, &local_18, 10, &local_830, 0x800)`.
6. Se o retorno não for `1`, falha.
7. Calcula `uVar5 = (local_830 << 8) | (local_82f - 2)`.
8. Exige `uVar5 > 0x2B` e `uVar5 % 11 == 0`.
9. `local_20 = uVar5 / 11` = número de registros de 11 bytes.
10. Inicializa contadores/limites:
    - `local_2c = 0`, `local_8 = 0`, `local_c = 0`, `local_28 = 0`, `local_1c = 0`, `local_30 = 0`, `local_24 = 0`, `maxValue = 0`.
11. Se houver registros:
    - `*(int *)(param_1 + 100) = 0` (contador de entradas).
    - Percorre os registros, avançando 11 bytes por vez.
    - O byte no índice 3 do registro (`puVar6[-7]`) é o tipo/código.
    - Trata casos especiais:
      - `0xB0`: chama `FUN_100d4f5a` com 3 bytes; calcula valor com `FUN_100d4f33`; se `local_1c == 0`, armazena, senão apenas recalcula.
      - `0xA0`: atualiza `local_2c` se sequencial; pode atualizar `local_c`.
      - `0xA1`: pode atualizar `local_8`.
      - `0xA2`: calcula valor; define `local_30` na primeira ocorrência; atualiza `local_24`/`maxValue`.
    - Para outros tipos dentro da faixa `[local_c, local_8]`, calcula valor e, se válido, registra uma entrada:
      - zera byte em `base + 0x68 + count`;
      - grava tipo em `base + 0xCC + count`;
      - grava `valor - 0x96` em `base + 0x130 + count*4`;
      - se tipo != `local_c`, pode calcular delta em `base + 700 + count*4`;
      - se tipo == `local_8`, grava `maxValue - valor` em `base + 0x2C0 + count*4`;
      - incrementa contador, exceto se bit 4 do byte de flags do registro estiver setado.
12. Após o loop, grava entrada sentinela:
    - tipo `0xAA`;
    - valor `local_24` em `base + 0x130 + count*4`;
    - incrementa contador.
13. Retorna `1`.

## Globais/estruturas (offsets)
Base = `param_1` (`iVar3`).

| Offset | Tipo | Uso |
|---|---:|---|
| `+100` / `0x64` | `int` | contador de entradas (`*_Dst`) |
| `+0x68 + i` | `byte` | flag/estado da entrada, zerado ao registrar |
| `+0xCC + i` | `byte` | tipo/código do registro ou `0xAA` sentinela |
| `+0x130 + i*4` | `int` | valor processado (`FUN_100d4f33(...) - 0x96`) |
| `+300` / `0x12C + i*4` | `int` | valor usado no cálculo de delta |
| `+0x2C0 + i*4` | `uint` | diferença `maxValue - valor` quando tipo == `local_8` |
| `+700` / `0x2BC + i*4` | `int` | delta calculado quando tipo != `local_c` |

Locais importantes:
- `local_830`, `local_82f`: bytes de cabeçalho do bloco lido.
- `local_822[2034]`: área de registros (inferência: buffer de 0x800 bytes iniciando em `&local_830`).
- `local_20`: quantidade de registros.
- `local_2c`: controle de sequência de seção (inferência).
- `local_c`, `local_8`: limites inferior/superior de tipo aceito (inferência).
- `local_1c`: valor associado a registro `0xB0` (inferência).
- `local_30`: base derivada do primeiro `0xA2` (inferência).
- `local_24` / `maxValue`: maior valor entre registros `0xA2` e entradas processadas.
- `local_28`: limiar do último valor aceito (inferência).

## Chamadas importantes
- `_memset`: limpeza do buffer e da área de destino.
- `FUN_100d485f(param_1, 8, &local_18, 10, &local_830, 0x800)`: leitura/carregamento do bloco; sucesso se retornar `1`.
- `FUN_100d4f5a(byte, byte, byte)`: processa 3 bytes de registro `0xB0` (inferência: parâmetro auxiliar/cor).
- `FUN_100d4f33(byte, byte, byte, byte)`: converte 4 bytes em `int`.

## Pseudocódigo limpo

```c
uint CarregarDadosDeSala(void *obj) // inferência
{
    int *countPtr;
    int base = (int)obj;
    byte buffer[0x800];
    int recordCount;
    int seq = 0;
    uint lowerType = 0, upperType = 0;
    int specialB0 = 0;
    int baseValue = 0;
    uint maxValue = 0;
    uint lastAccepted = 0;
    byte header[10];

    if (obj == NULL) return 0;

    memset(buffer, 0, 0x800);
    countPtr = (int *)(base + 100);
    memset(countPtr, 0, 0x3EC);

    header[0] = 0x43; header[1] = 0; header[2] = 2; header[3] = 0;
    header[4] = 0; header[5] = 0; header[6] = 1; header[7] = 8;
    header[8] = 0; header[9] = 0;

    if (FUN_100d485f(obj, 8, header, 10, buffer, 0x800) != 1)
        return 0;

    uint total = ((uint)buffer[0] << 8) | (buffer[1] - 2);
    if (total <= 0x2B || (total % 11) != 0)
        return 0;

    recordCount = total / 11;
    if (recordCount <= 0)
        return 1; // inferência: caminho de sucesso após validação

    *countPtr = 0;
    byte *p = buffer + 2; // início dos registros de 11 bytes (inferência)

    for (; recordCount > 0; recordCount--, p += 11) {
        byte type = p[3];

        if (type == 0xB0) {
            FUN_100d4f5a(p[4], p[5], p[6]);
            int value = FUN_100d4f33(p[7], p[8], p[9], p[10]);
            if (specialB0 == 0) specialB0 = value;
            else FUN_100d4f33(p[7], p[8], p[9], p[10]);
        }
        else if (type == 0xA0) {
            if (seq + 1 == p[0]) seq = p[0];
            uint v = p[8];
            if ((int)lowerType < (int)v && (int)upperType < (int)v)
                lowerType = v;
        }
        else if (type == 0xA1) {
            uint v = p[8];
            if ((int)lowerType <= (int)v && (int)upperType < (int)v)
                upperType = v;
        }
        else if (type == 0xA2) {
            uint value = FUN_100d4f33(p[7], p[8], p[9], p[10]);
            if (baseValue == 0) baseValue = value - 0x96;
            if (maxValue < value) {
                maxValue = value;
                lastAccepted = 0; // mantém controle de máximo
            }
        }
        else if (type >= 0xB7 && type <= 0xBF || type >= 0xC2) {
            // tipos aceitos na faixa de processamento
        }
        else if (type < 0xB1 && type != 0xA0 && type != 0xA1 && type != 0xA2 && type != 0xB0) {
            // cai no processamento genérico abaixo
        }
        else {
            continue; // tipos excluídos: 0xB1..0xB6, 0xC0, 0xC1
        }

        // Processamento genérico para tipos dentro da faixa
        if (lowerType <= type && type <= upperType) {
            uint value = FUN_100d4f33(p[7], p[8], p[9], p[10]);

            if (maxValue < value)
                maxValue = value + 1;

            if (lastAccepted <= value && value < maxValue) {
                lastAccepted = value;

                ((byte *)(base + 0x68))[*countPtr] = 0;
                ((byte *)(base + 0xCC))[*countPtr] = type;

                int *entryValue = (int *)(base + 0x130 + (*countPtr) * 4);
                *entryValue = value - 0x96;

                if (type != lowerType) {
                    int *deltaPtr = (int *)(base + 700 + (*countPtr) * 4);
                    if (*deltaPtr == 0)
                        *deltaPtr = *entryValue - *(int *)(base + 300 + (*countPtr) * 4);
                }

                if (type == upperType) {
                    *(uint *)(base + 0x2C0 + (*countPtr) * 4) =
                        maxValue - *entryValue;
                }

                if ((p[1] & 4) == 0)
                    (*countPtr)++;
            }
        }
    }

    // Entrada sentinela
    ((byte *)(base + 0x68))[*countPtr] = 0;
    ((byte *)(base + 0xCC))[*countPtr] = 0xAA;
    int sentinelIndex = *countPtr;
    *(uint *)(base + 0x130 + sentinelIndex * 4) = maxValue; // local_24
    (*countPtr)++;

    return 1;
}
```

Observação: a reconstrução acima preserva os offsets e a lógica observada; nomes de funções/estruturas e semântica de jogo são inferências.