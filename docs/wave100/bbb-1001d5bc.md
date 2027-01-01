# Relatório de tradução — `FUN_1001d5bc`

## Nome provável
`Carregar/parsear chunks de arquivo em destino` (inferência), possivelmente rotina de carga de modelo/mesh do Blitz3D (inferência).

## Assinatura
```c
int FUN_1001d5bc(int param_1, int param_2, int param_3)
```

## Parâmetros
- `param_1`: objeto/estrutura de destino ou contexto de carga. Offset `+8` usado como limite/tamanho do processamento (inferência).
- `param_2`: estrutura/buffer de origem. Offset `+4` é ponteiro para dados bytes; offset `+8` é valor passado à busca e guardado em `uVar1` (inferência: tamanho/parâmetro de busca).
- `param_3`: estrutura auxiliar. Offset `+8` é incremento/stride usado após cada bloco encontrado (inferência).

## Passo a passo
1. Lê `uVar1 = param_2->field8`.
2. Inicializa `uVar5 = 0` (posição inicial de busca).
3. Lê `iVar2 = param_3->field8`.
4. Se `param_1->field8 != 0`, entra no loop.
5. Obtém ponteiro de dados de `param_2->field4`; se for nulo, usa buffer padrão `DAT_100d1424`.
6. Chama `FUN_10001f29(puVar3, uVar5, param_2->field8)` para encontrar próximo bloco/marcador a partir de `uVar5`.
7. Se o resultado for igual a `DAT_100d1420`, interrompe o loop.
8. Chama `FUN_1001dd93(iVar4, uVar1, param_3, 0, DAT_100d1420)` para processar o bloco encontrado.
9. Atualiza `uVar5 = iVar4 + iVar2`.
10. Repete enquanto `uVar5 < param_1->field8` (comparação sem sinal).
11. Se `param_2 != 0`, chama `FUN_10004083()` e depois `FUN_10003f9a(param_2)`.
12. Se `param_3 != 0`, chama `FUN_10004083()` e depois `FUN_10003f9a(param_3)`.
13. Retorna `param_1`.

## Globais / estruturas (offsets)
- `DAT_100d1420`: valor sentinela/marcador de fim ou identificador especial (inferência).
- `DAT_100d1424`: buffer padrão usado quando `param_2->field4` é nulo (inferência).
- `param_1 + 8`: limite/tamanho do processamento; lido como `int` na condição inicial e como `uint` na comparação do loop.
- `param_2 + 4`: ponteiro para dados bytes (`undefined1 *`).
- `param_2 + 8`: valor usado na busca e repassado como segundo argumento lógico de processamento.
- `param_3 + 8`: incremento aplicado à posição de busca após cada bloco.

## Chamadas importantes
- `FUN_10001f29(puVar3, uVar5, *(param_2 + 8))`: busca próxima ocorrência/marcador a partir da posição atual.
- `FUN_1001dd93(iVar4, uVar1, param_3, 0, DAT_100d1420)`: processa o bloco encontrado.
- `FUN_10004083()`: provável preparação/liberação de contexto antes de destruir objeto (inferência).
- `FUN_10003f9a(param)`: provável destruição/liberação do objeto `param_2` ou `param_3` (inferência).

## Pseudocódigo limpo
```c
int FUN_1001d5bc(int dst, int src, int aux)
{
    uint searchPos = 0;
    uint srcValue = src->field8;          // uVar1
    int auxStep = aux->field8;            // iVar2

    if (dst->field8 != 0) {
        do {
            unsigned char *data = src->field4;
            if (data == NULL) {
                data = DAT_100d1424;
            }

            int found = FUN_10001f29(data, searchPos, src->field8);

            if (found == DAT_100d1420) {
                break;
            }

            FUN_1001dd93(found, srcValue, aux, 0, DAT_100d1420);

            searchPos = found + auxStep;
        } while (searchPos < (uint)dst->field8);
    }

    if (src != 0) {
        FUN_10004083();
        FUN_10003f9a(src);
    }

    if (aux != 0) {
        FUN_10004083();
        FUN_10003f9a(aux);
    }

    return dst;
}
```