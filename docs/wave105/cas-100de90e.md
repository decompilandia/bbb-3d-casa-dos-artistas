# Relatório de função decompilada

## Nome provável
`FUN_100de90e` — provável rotina de **aproximação/ajuste incremental de um valor inteiro até um alvo**, com marcação de alteração (inferência).

## Assinatura observada
```c
void FUN_100de90e(int param_1)
```

- `param_1`: ponteiro para uma estrutura/instância (inferência).
- Retorno: `void`.

## Parâmetros e campos acessados

| Expressão | Tipo observado | Interpretação provável |
|---|---:|---|
| `param_1 + 0x10` | `int*`/ponteiro | ponteiro para estrutura interna `iVar1` (inferência) |
| `param_1 + 0x4c` | `int` | valor-alvo a ser alcançado (inferência) |
| `param_1 + 0x50` | `byte` | multiplicador do passo de ajuste (inferência) |
| `iVar1 + 0x24` | `int` | valor atual sendo ajustado (inferência) |
| `iVar1 + 0x20` | `byte` | flags/estado; bit 0 é ativado (inferência) |

## Passo a passo

1. Obtém `iVar1 = *(int *)(param_1 + 0x10)`.
2. Lê o valor atual em `iVar1 + 0x24`.
3. Lê o alvo em `param_1 + 0x4c`.
4. Se o valor atual for menor que o alvo:
   - calcula `iVar2 = atual + (byte)(param_1 + 0x50) * 4`;
   - grava esse valor em `iVar1 + 0x24`;
   - se o novo valor ultrapassar o alvo, limita ao alvo.
5. Se, após o passo anterior, o alvo for menor que o valor atual:
   - calcula `iVar2 = atual - (byte)(param_1 + 0x50) * 4`;
   - grava esse valor em `iVar1 + 0x24`;
   - se o novo valor ficar abaixo do alvo, limita ao alvo.
6. Ativa o bit 0 do byte em `iVar1 + 0x20` (`|= 1`), provavelmente marcando a estrutura como alterada/dirty (inferência).

## Observações de controle de fluxo

- A função trata separadamente aproximação para cima e para baixo.
- O passo efetivo é `4 * *(byte)(param_1 + 0x50)`.
- Há clamping para evitar ultrapassar o alvo.
- Se o passo for `0`, o valor não muda, mas a flag de alteração ainda é ativada (inferência).
- Não há chamadas a outras funções no corpo decompilado.

## Chamadas importantes
- Nenhuma chamada de função aparece no corpo decompilado.

## Pseudocódigo limpo

```c
void FUN_100de90e(int param_1)
{
    int *inner = *(int **)(param_1 + 0x10);   // inferência
    int *current = (int *)((char *)inner + 0x24); // inferência
    int target = *(int *)(param_1 + 0x4c);      // inferência
    unsigned char stepMul = *(unsigned char *)(param_1 + 0x50); // inferência
    int step = stepMul * 4;

    if (*current < target) {
        int next = *current + step;
        *current = next;
        if (target < next) {
            *current = target;
        }
    }

    if (target < *current) {
        int next = *current - step;
        *current = next;
        if (next < target) {
            *current = target;
        }
    }

    // marca bit 0 como alterado (inferência)
    *((unsigned char *)inner + 0x20) |= 1;
}
```

## Limitações
- Nomes semânticos dos campos são inferências; os offsets (`0x10`, `0x20`, `0x24`, `0x4c`, `0x50`) são os únicos valores observáveis no decompilado.