# Relatório de função `FUN_100bfa10`

## Nome provável
`AtualizarEstadoAnimacao` (inferência) — função que avança/atualiza o estado de animação de uma entidade/objeto e, se a atualização for aceita, reinicializa buffers internos e sincroniza o frame atual.

## Parâmetros
- `param_1`: ponteiro para a estrutura principal da entidade/objeto (inferência).

## Passo a passo
1. Obtém `iVar2 = *(param_1 + 0x198)`, ponteiro para uma estrutura de estado de animação (inferência).
2. Obtém `objA = *(param_1 + 0x194)`, ponteiro para um controlador/objeto auxiliar com tabela virtual (inferência).
3. Acumula em `objA + 0x14` o valor `iVar2->+0x10 / 8`.
4. Zera `iVar2->+0x10`.
5. Chama o método virtual em `objA + 8`, passando `param_1`, e armazena o resultado em `uVar3`.
6. Se o resultado for não zero:
   - Zera um array de inteiros em `iVar2 + 0x14`, com quantidade `*(param_1 + 0x124)`.
   - Copia `*(param_1 + 0xfc)` para `iVar2 + 0x24`.
   - Se `*(param_1 + 0x17c) == 0`, define `iVar2->+0x08 = 0`.
   - Retorna `1`.
7. Caso contrário, retorna o valor original de `uVar3`.

## Globais/estruturas (offsets observados)
- `param_1 + 0x124`: quantidade de elementos do array em `iVar2 + 0x14` (inferência: número de canais/bones/entradas).
- `param_1 + 0x17c`: flag condicional; se zero, limpa byte em `iVar2 + 0x08`.
- `param_1 + 0x194`: ponteiro para controlador auxiliar com vtable.
- `param_1 + 0x198`: ponteiro para estrutura de estado de animação.
- `param_1 + 0xfc`: valor copiado para `iVar2 + 0x24` (inferência: frame/tempo atual).
- `iVar2 + 0x08`: byte/flag de estado.
- `iVar2 + 0x10`: acumulador inteiro, dividido por 8 e transferido para `objA + 0x14`.
- `iVar2 + 0x14`: início de array de inteiros zerado no sucesso.
- `iVar2 + 0x24`: campo sincronizado com `param_1 + 0xfc`.
- `objA + 0x08`: ponteiro de função virtual chamada com `param_1`.
- `objA + 0x14`: campo acumulador do controlador auxiliar.

## Chamadas importantes
- Chamada virtual: `(*(objA->vtable_or_methods + 8))(param_1)` (inferência: método de atualização/validação de animação).

## Pseudocódigo limpo

```c
uint AtualizarEstadoAnimacao(void *entidade)
{
    AnimState *estado = *(AnimState **)((char *)entidade + 0x198);
    AuxController *ctrl = *(AuxController **)((char *)entidade + 0x194);

    ctrl->campo_0x14 += estado->campo_0x10 / 8;
    estado->campo_0x10 = 0;

    unsigned char ok = ctrl->metodo_0x08(entidade);

    if (ok) {
        int count = *(int *)((char *)entidade + 0x124);
        int *arr = (int *)((char *)estado + 0x14);

        for (int i = 0; i < count; i++) {
            arr[i] = 0;
        }

        estado->campo_0x24 = *(int *)((char *)entidade + 0xfc);

        if (*(int *)((char *)entidade + 0x17c) == 0) {
            estado->campo_0x08 = 0;
        }

        return 1;
    }

    return ok;
}
```