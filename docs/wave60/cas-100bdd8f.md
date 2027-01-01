# FUN_100bdd8f — provável inicializador/alocador de buffers por elemento/superfície (inferência)

## Assinatura
```c
void FUN_100bdd8f(int *param_1, char param_2)
```

## Parâmetros
- `param_1`: ponteiro para estrutura/objeto principal (inferência: mesh/objeto com múltiplos elementos ou superfícies).
- `param_2`: flag booleana; quando não zero, dispara chamada virtual com código de erro/estado `4`.

## Variáveis locais relevantes
- `piVar1`: cópia de `param_1`.
- `puVar2`: ponteiro para bloco alocado de `0x50` bytes.
- `iVar4`: valor calculado a partir de `param_1[0x46]` e da flag em `param_1[0x68]+8`.
- `piVar5`: ponteiro de iteração sobre elementos/superfícies.
- contador de laço reutiliza `param_1` como inteiro.

## Passo a passo
1. Salva `param_1` em `piVar1`.
2. Aloca `0x50` bytes usando o alocador referenciado por `param_1[1]`, com argumentos `(param_1, 1, 0x50)`.
3. Armazena o bloco alocado em `param_1[0x61]`.
4. Define o primeiro dword do bloco como `&LAB_100bdf11` (inferência: callback/destrutor/vtable auxiliar).
5. Se `param_2 != 0`:
   - define `*(param_1[0] + 0x14) = 4`;
   - chama a função virtual em `*param_1` com `param_1`.
6. Verifica o byte em `param_1[0x68] + 8`:
   - se for `0`: `iVar4 = param_1[0x46]`;
   - caso contrário:
     - se `param_1[0x46] < 2`: define `*(param_1[0] + 0x14) = 0x2f` (47) e chama a função virtual em `*param_1`;
     - chama `FUN_100bde64(param_1)`;
     - `iVar4 = param_1[0x46] + 2`.
7. Zera `param_1` para uso como contador.
8. Se `piVar1[9] > 0`:
   - `piVar5 = piVar1[0x31] + 0x24` bytes;
   - `puVar2 += 2` (pula os dois primeiros dwords do bloco alocado);
   - para cada elemento:
     - aloca/chama função em `piVar1[1] + 8` com:
       - `piVar1`
       - `1`
       - `piVar5[-2] * *piVar5`
       - `((piVar5[-6] * *piVar5) / piVar1[0x46]) * iVar4`
     - incrementa contador;
     - armazena resultado em `*puVar2`;
     - avança `puVar2`;
     - avança `piVar5` por `0x15` ints (`0x54` bytes).
9. Retorna.

## Globais/estruturas e offsets
| Acesso | Offset aproximado | Uso |
|---|---:|---|
| `param_1[0]` | `0x00` | ponteiro base/vtable; `*param_1` é função virtual #0 |
| `param_1[1]` | `0x04` | alocador/objeto de memória |
| `param_1[9]` | `0x24` | contador de elementos/superfícies |
| `param_1[0x31]` | `0xC4` | ponteiro para estrutura/array de elementos |
| `param_1[0x46]` | `0x118` | valor inteiro usado no cálculo de tamanhos |
| `param_1[0x61]` | `0x184` | ponteiro para bloco alocado de `0x50` bytes |
| `param_1[0x68]` | `0x1A0` | ponteiro para estrutura cujo byte `+8` é flag |
| bloco alocado `+0` | `0x00` | `&LAB_100bdf11` |
| bloco alocado `+8` | `0x08` | início do array de resultados `uVar3` |
| `piVar5` inicial | base `+ 0x24` bytes | ponto de leitura dentro do elemento |
| `piVar5[-6]` | base `+ 0x0C` bytes relativo ao elemento inicial | campo usado no cálculo |
| `piVar5[-2]` | base `+ 0x1C` bytes relativo ao elemento inicial | campo usado no cálculo |
| `*piVar5` | base `+ 0x24` bytes relativo ao elemento inicial | campo usado no cálculo |
| avanço do laço | `0x54` bytes | stride entre elementos |

## Chamadas importantes
- `(**(code **)param_1[1])(param_1, 1, 0x50)`: alocação inicial do bloco de `0x50` bytes.
- `(**(code **)*param_1)(param_1)`: chamada virtual #0, usada para sinalizar estados/códigos `4` e `0x2f`.
- `FUN_100bde64(param_1)`: auxiliar chamado no ramo com flag ativa (inferência: ajusta `param_1[0x46]` ou estado relacionado).
- `(**(code **)(piVar1[1] + 8))(...)`: alocação/processamento por elemento/superfície.

## Pseudocódigo limpo
```c
void FUN_100bdd8f(int *obj, char flag)
{
    int *saved = obj;
    undefined4 *block = alloc(obj, 1, 0x50); // obj[1]

    obj[0x61] = (int)block;
    block[0] = &LAB_100bdf11;

    if (flag != 0) {
        *(int *)(obj[0] + 0x14) = 4;
        vcall0(obj); // *obj
    }

    int iVar4;
    if (*(char *)(obj[0x68] + 8) == 0) {
        iVar4 = obj[0x46];
    } else {
        if (obj[0x46] < 2) {
            *(int *)(obj[0] + 0x14) = 0x2f;
            vcall0(obj);
        }
        FUN_100bde64(obj);
        iVar4 = obj[0x46] + 2;
    }

    int count = 0;
    if (saved[9] > 0) {
        int *p = (int *)(saved[0x31] + 0x24);
        undefined4 *out = block + 2;

        while (count < saved[9]) {
            undefined4 value = alloc2(
                saved,
                1,
                p[-2] * p[0],
                ((p[-6] * p[0]) / saved[0x46]) * iVar4
            ); // saved[1] + 8

            count++;
            *out = value;
            out++;
            p += 0x15;
        }
    }
}
```