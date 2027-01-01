# Relatório de função decompilada

## Nome provável
`FUN_1004fdf0` — provável rotina de inicialização/atualização de projeção ou viewport de câmera/objeto 3D (inferência), executada uma vez enquanto a flag em `+0x34c` estiver desligada.

## Assinatura observada
```c
int __fastcall FUN_1004fdf0(int param_1)
```

- `param_1`: ponteiro para uma estrutura/objeto (inferência: instância de câmera ou objeto gráfico).
- Retorno: `param_1 + 0x280` (inferência: ponteiro para subestrutura, matriz ou bloco dependente).

## Passo a passo
1. Verifica se o byte em `param_1 + 0x34c` é `'\0'`.
2. Se for zero, calcula:
   - `fVar1 = (float[param_1 + 0x270] + float[param_1 + 0x270]) / float[param_1 + 0x230]`
   - `fVar2 = ((int[param_1 + 0x240] / int[param_1 + 0x23c]) * fVar1`
3. Armazena `fVar1` em `param_1 + 0x278`.
4. Armazena `fVar2` em `param_1 + 0x27c`.
5. Se `param_1 + 0x280 != 0` (equivalente a `param_1 != -0x280`), chama `FUN_100500f0` com:
   - `*(param_1 + 0x270)`
   - `*(param_1 + 0x274)`
   - `fVar1`
   - `fVar2`
6. Marca `param_1 + 0x34c = 1`, indicando que a inicialização já ocorreu.
7. Retorna `param_1 + 0x280`.

O bloco com `ExceptionList`, `puStack_8`, `local_c` e `local_4` corresponde à infraestrutura de tratamento de exceções gerada pelo compilador e não altera a lógica principal observada.

## Globais / estrutura (offsets)
| Offset | Tipo observado | Uso |
|---|---:|---|
| `+0x230` | `float` | Denominador no cálculo de `fVar1`. |
| `+0x23c` | `int` | Denominador da razão usada em `fVar2`. |
| `+0x240` | `int` | Numerador da razão usada em `fVar2`. |
| `+0x270` | `float` | Valor usado duas vezes no numerador de `fVar1`; também passado para `FUN_100500f0`. |
| `+0x274` | `undefined4`/`float` | Passado como segundo argumento para `FUN_100500f0`. |
| `+0x278` | `float` | Recebe `fVar1`. |
| `+0x27c` | `float` | Recebe `fVar2`. |
| `+0x280` | endereço retornado | Inferência: subestrutura/matrix/bloco associado. |
| `+0x34c` | `char`/`byte` | Flag de inicialização; `0` = não inicializado, `1` = inicializado. |

## Chamadas importantes
- `FUN_100500f0(*(param_1 + 0x270), *(param_1 + 0x274), fVar1, fVar2)`  
  Chamada condicional, provavelmente inicializa ou atualiza uma estrutura dependente usando os valores calculados (inferência).

## Pseudocódigo limpo
```c
int __fastcall FUN_1004fdf0(int obj)
{
    if (obj->initialized_0x34c == 0) {
        float fVar1 = (obj->value_0x270 + obj->value_0x270) / obj->value_0x230;
        float fVar2 = ((float)obj->value_0x240 / (float)obj->value_0x23c) * fVar1;

        obj->value_0x278 = fVar1;
        obj->value_0x27c = fVar2;

        if (obj + 0x280 != 0) {
            FUN_100500f0(obj->value_0x270, obj->value_0x274, fVar1, fVar2);
        }

        obj->initialized_0x34c = 1;
    }

    return obj + 0x280;
}
```