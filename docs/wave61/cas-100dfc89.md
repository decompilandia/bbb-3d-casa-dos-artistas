# Relatório de função decompilada

## Nome provável
`AtualizarTransicaoParaAlvo` (inferência) — avança um valor atual (`iVar2+0x24`) em direção a um alvo (`param_2+0x4c`), com passo selecionável, e marca conclusão quando atinge/cruza o alvo.

## Assinatura provável
```c
void AtualizarTransicaoParaAlvo(void *param_1, void *param_2);
```

## Parâmetros
- `param_1`: objeto/contexto que contém flags de comportamento; usa o bit `0x20` do campo `+0x5c8` para escolher a velocidade (inferência).
- `param_2`: objeto de transição/interpolação; contém ponteiro para o estado atual, alvo, velocidades e flags.

## Passo a passo
1. Obtém `iVar2 = param_2->ptr_estado` (`param_2 + 0x10`).
2. Se `param_2->concluido` (`param_2 + 0x51`) for diferente de zero, retorna imediatamente.
3. Lê o valor atual `iVar3 = iVar2->valor_atual` (`iVar2 + 0x24`).
4. Compara o valor atual com o alvo `param_2->alvo` (`param_2 + 0x4c`):
   - Se atual < alvo:
     - Escolhe velocidade:
       - se bit `0x20` de `param_1 + 0x5c8` for 0: `param_2 + 0x40`;
       - caso contrário: `param_2 + 0x50`.
     - Incrementa o valor atual por `velocidade * 4`.
     - Se ainda for menor que o alvo, vai para o final.
   - Se atual > alvo:
     - Se atual <= alvo, vai para o final.
     - Escolhe a mesma velocidade conforme o bit `0x20`.
     - Decrementa o valor atual por `velocidade * 4`.
     - Se ainda for maior que o alvo, vai para o final.
5. Se atingiu ou cruzou o alvo:
   - Fixa `iVar2->valor_atual` exatamente no alvo.
   - Marca `param_2->concluido = 1`.
6. No final, marca `iVar2->flags |= 1` (`iVar2 + 0x20`).

## Globais / estruturas (offsets)
- `param_1 + 0x5c8`: byte de flags; bit `0x20` seleciona qual velocidade usar (inferência).
- `param_2 + 0x10`: ponteiro para estrutura de estado (`iVar2`) (inferência).
- `param_2 + 0x40`: byte de velocidade/step A (inferência).
- `param_2 + 0x4c`: int alvo (inferência).
- `param_2 + 0x50`: byte de velocidade/step B (inferência).
- `param_2 + 0x51`: byte de conclusão/lock; se não zero, função não faz nada (inferência).
- `iVar2 + 0x20`: byte de flags; bit 0 é ativado ao final (inferência: dirty/alterado).
- `iVar2 + 0x24`: int valor atual sendo interpolado (inferência).

## Chamadas importantes
- Nenhuma chamada de função externa identificada no decompilado.

## Pseudocódigo limpo
```c
void AtualizarTransicaoParaAlvo(void *param_1, void *param_2)
{
    Estado *estado = *(Estado **)((char *)param_2 + 0x10);

    if (*(unsigned char *)((char *)param_2 + 0x51) != 0)
        return;

    int atual = estado->valor_atual;
    int alvo = *(int *)((char *)param_2 + 0x4c);

    unsigned char velocidade;

    if (atual < alvo) {
        if ((*(unsigned char *)((char *)param_1 + 0x5c8) & 0x20) == 0)
            velocidade = *(unsigned char *)((char *)param_2 + 0x40);
        else
            velocidade = *(unsigned char *)((char *)param_2 + 0x50);

        estado->valor_atual = atual + (unsigned int)velocidade * 4;

        if (estado->valor_atual < alvo)
            goto fim;
    } else {
        if (atual <= alvo)
            goto fim;

        if ((*(unsigned char *)((char *)param_1 + 0x5c8) & 0x20) == 0)
            velocidade = *(unsigned char *)((char *)param_2 + 0x40);
        else
            velocidade = *(unsigned char *)((char *)param_2 + 0x50);

        estado->valor_atual = atual - (unsigned int)velocidade * 4;

        if (alvo <= estado->valor_atual)
            goto fim;
    }

    estado->valor_atual = alvo;
    *(unsigned char *)((char *)param_2 + 0x51) = 1;

fim:
    estado->flags |= 1;
}
```