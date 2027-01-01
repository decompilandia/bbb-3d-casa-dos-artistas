# Relatório de tradução — `FUN_100cf1bf`

## Nome provável
`ProcessLockedBuffer` / rotina interna de processamento de buffer bloqueado (inferência). A função não retorna valor e opera sobre um buffer/estrutura global, executando callbacks registrados.

## Parâmetros
- `param_1` (`int`): valor usado no cálculo do endereço base do buffer; provável índice, dimensão ou profundidade em bits (inferência).
- `param_2` (`undefined4`): valor repassado aos callbacks; provável cor, contexto ou parâmetro auxiliar (inferência).

## Passo a passo
1. Obtém `iVar2` a partir de `*(int *)(PTR_DAT_1011b8c4 + 0x30)`.
2. Verifica se `*(int *)(*(int *)(PTR_DAT_1011b8c4 + 0xaac) + 0x5c)` é diferente de zero.
3. Se a condição for verdadeira:
   - Marca `PTR_DAT_1011b8c4[0x6d] = 1`.
   - Calcula `iVar1 = (((*(int *)(iVar2 + 0x18) * param_1) / 8) * *(int *)(iVar2 + 0x1c)) + *(int *)(iVar2 + 0x24)`.
   - Inicializa `iVar2 = iVar1`.
   - Percorre a lista ligada iniciada em `*(undefined4 **)(PTR_DAT_1011b8c4 + 0x158c)`.
   - Para cada nó:
     - Verifica se o nó não é nulo.
     - Verifica se `*(char *)(nó + 24)` é diferente de zero.
     - Verifica se `nó[4]` contém um ponteiro de função válido.
     - Se válido, chama `nó[4](iVar1, iVar2, param_2, nó[7])` e atualiza `iVar2` com o retorno.
   - Ao final, marca `PTR_DAT_1011b8c4[0x6d] = 0`.
4. Retorna.

## Globais / estruturas (offsets observados)
- `PTR_DAT_1011b8c4`: ponteiro global principal do estado/runtime (inferência).
- `PTR_DAT_1011b8c4 + 0x30`: ponteiro para estrutura de buffer/superfície usada no cálculo (inferência).
- `PTR_DAT_1011b8c4 + 0x6d`: byte de estado/flag, ativado durante o processamento e desativado ao final (inferência).
- `PTR_DAT_1011b8c4 + 0xaac`: ponteiro para outra estrutura; seu campo `+0x5c` controla se a rotina executa.
- `PTR_DAT_1011b8c4 + 0x158c`: cabeça da lista ligada de callbacks/nós.
- Estrutura apontada por `iVar2`:
  - `+0x18`: valor usado como largura/fator no cálculo (inferência).
  - `+0x1c`: valor usado como multiplicador no cálculo (inferência).
  - `+0x24`: endereço base somado ao resultado (inferência).
- Estrutura de nó da lista:
  - `+0` (`nó[0]`): próximo nó (`next`).
  - `+16` (`nó[4]`): ponteiro de função/callback.
  - `+24` (`*(char *)(nó + 6)` em aritmética de `undefined4 *`): byte de ativação.
  - `+28` (`nó[7]`): dado auxiliar passado ao callback.

## Chamadas importantes
- Chamadas indiretas via `nó[4]`, com assinatura observada:
  ```c
  iVar2 = callback(iVar1, iVar2, param_2, nó[7]);
  ```
- Não há chamadas nomeadas diretamente no trecho; a execução depende dos callbacks registrados na lista.

## Pseudocódigo limpo
```c
void ProcessLockedBuffer(int param_1, undefined4 param_2)
{
    int buffer = *(int *)(g_state + 0x30);

    if (*(int *)(*(int *)(g_state + 0xaac) + 0x5c) != 0) {
        g_state[0x6d] = 1;

        int baseAddress =
            (((*(int *)(buffer + 0x18) * param_1) / 8) *
             *(int *)(buffer + 0x1c)) +
            *(int *)(buffer + 0x24);

        int currentAddress = baseAddress;

        for (Node *node = *(Node **)(g_state + 0x158c);
             node != (Node *)(g_state + 0x158c);
             node = node->next) {

            if (node != NULL &&
                node->active != 0 &&
                node->callback != NULL) {
                currentAddress = node->callback(
                    baseAddress,
                    currentAddress,
                    param_2,
                    node->userData
                );
            }
        }

        g_state[0x6d] = 0;
    }
}
```