# Relatório de tradução — `FUN_1009f0db`

## Nome provável
`AplicarTexturaEmSlot` / `DefinirTexturaEmSlot` (inferência). A função parece atualizar um slot de textura associado a uma estrutura de superfície/brush/mesh, usando um descritor de textura e um contexto gráfico.

## Parâmetros
- `param_1`: ponteiro para objeto/contexto gráfico; o dispositivo/contexto usado está em `param_1 + 0x18` (inferência).
- `param_2`: deslocamento em bytes para o slot de textura dentro da base apontada por `param_3 + 8` (inferência; o código soma diretamente, sem multiplicação visível).
- `param_3`: ponteiro para estrutura de superfície/brush/mesh (inferência), com flags em `+0`, ponteiro de validação em `+4` e base de slots em `+8`.
- `param_4`: ponteiro para descritor de textura (inferência), com flags em `+0`, buffer/nome em `+8`, valor inteiro em `+0x14` e recurso existente em `+0x18`.

## Passo a passo
1. Configura tratamento de exceção SEH (`DAT_101016e8`, `LAB_100a119c`).
2. Valida `param_3`:
   - se `*(param_3 + 4) == 0`, retorna;
   - se o byte em `*(param_3 + 4) + 8` for `'\0'`, retorna;
   - se `*(param_3 + 8) == 0`, retorna.
3. Calcula o slot:
   - `piVar1 = *(param_3 + 8) + 0xC + param_2`.
4. Se `param_3` não tiver bit `0x08` em suas flags:
   - Se `param_4` não tiver bit `0x01`:
     - Se `*(param_4 + 0x18) == 0`: tenta iniciar/preparar operação e carregar textura com `*(param_4 + 0x14)`; atribui ao slot.
     - Senão: valida recurso existente em `*(param_4 + 0x18)`; se bit `0x04` de `param_4` estiver ativo carrega com parâmetro `1`, senão carrega sem terceiro parâmetro; atribui usando rotinas específicas.
   - Se `param_4` tiver bit `0x01`: prepara operação, atribui contexto/valor ao slot; se `*(param_4 + 0x14) == 4` e `*piVar1 != 0`, carrega textura de `param_4 + 8` para o slot.
5. Se `param_3` tiver bit `0x08`:
   - prepara operação;
   - define `*piVar1 = *(param_1 + 0x18)`;
   - carrega textura de `param_4 + 8` usando esse valor;
   - armazena resultado em `*piVar1`.
6. Em falhas de validação/preparação, chama `FUN_1009eabc()` (inferência: erro/limpeza).

## Globais / estruturas e offsets
- `param_3 + 0x00`: byte de flags; bit `0x08` testado.
- `param_3 + 0x04`: ponteiro para estrutura associada; `+8` dessa estrutura é byte de validade/status.
- `param_3 + 0x08`: ponteiro base; slot fica em `base + 0x0C + param_2`.
- `param_4 + 0x00`: byte de flags; bits `0x01` e `0x04` testados.
- `param_4 + 0x08`: buffer/nome passado a `FUN_1009f306`.
- `param_4 + 0x14`: inteiro usado como tamanho/contagem/formato (inferência).
- `param_4 + 0x18`: ponteiro para recurso de textura existente (inferência).
- `param_1 + 0x18`: contexto/dispositivo gráfico (inferência).
- `DAT_101016e8`, `LAB_100a119c`: dados/handler de SEH, sem semântica de negócio aparente.

## Chamadas importantes
- `FUN_100a76a8(ctx, 1)`: provável início/preparação de operação gráfica (inferência).
- `FUN_100a76c4(piVar1, 1)`: provável validação/preparação do slot (inferência).
- `FUN_100a76e0(ptr)`: provável validação de recurso existente (inferência).
- `FUN_1009f306(ctx, nome, ...)`: provável carregamento/criação de textura (inferência).
- `FUN_1009a1d0(slot, textura)`: provável atribuição simples de textura ao slot (inferência).
- `FUN_100996b5(slot, recurso, textura)`: provável atribuição com flags (inferência).
- `FUN_100996ae(slot, recurso, textura)`: provável atribuição padrão (inferência).
- `FUN_1009eabc()`: provável tratamento de erro/limpeza (inferência).

## Pseudocódigo limpo
```c
void FUN_1009f0db(ObjetoGrafico *param_1, int param_2,
                   SuperficieOuBrush *param_3, DescritorTextura *param_4)
{
    // SEH omitido

    if (param_3 == NULL || param_3->ptrValidacao == NULL) return;
    if (param_3->ptrValidacao->valido == 0) return;
    if (param_3->base == NULL) return;

    int *slot = (int *)(param_3->base + 0x0C + param_2);

    if (!(param_3->flags & 0x08)) {
        if (!(param_4->flags & 0x01)) {
            if (param_4->recursoExistente == 0) {
                if (iniciar(param_1->ctx, 1) && preparar(slot, 1)) {
                    void *tex = carregarTextura(param_1->ctx,
                                                param_4->nomeOuBuffer,
                                                param_4->valor);
                    atribuir(slot, tex);
                    return;
                }
            } else {
                if (iniciar(param_1->ctx, 1) && preparar(slot, 1) &&
                    validar(param_4->recursoExistente)) {
                    if (param_4->flags & 0x04) {
                        void *tex = carregarTextura(param_1->ctx,
                                                    param_4->nomeOuBuffer, 1);
                        atribuirComFlags(slot, param_4->recursoExistente, tex);
                    } else {
                        void *tex = carregarTextura(param_1->ctx,
                                                    param_4->nomeOuBuffer);
                        atribuirPadrao(slot, param_4->recursoExistente, tex);
                    }
                    return;
                }
            }
        } else {
            if (iniciar(param_1->ctx, 1) && preparar(slot, 1)) {
                atribuir(slot, param_1->ctx, param_4->valor);

                if (param_4->valor != 4) return;
                if (*slot == 0) return;

                void *tex = carregarTextura(*slot, param_4->nomeOuBuffer);
                *slot = (int)tex;
                return;
            }
        }
    } else {
        if (iniciar(param_1->ctx, 1) && preparar(slot, 1)) {
            *slot = (int)param_1->ctx;

            void *tex = carregarTextura(*slot, param_4->nomeOuBuffer);
            *slot = (int)tex;
            return;
        }
    }

    FUN_1009eabc(); // provável erro/limpeza (inferência)
}
```