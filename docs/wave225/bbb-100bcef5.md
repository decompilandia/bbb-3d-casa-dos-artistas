# Relatório de Análise: `FUN_100bcef5`

## 1. Nome Provável
`Wrapper_FUN_100b8d85` (inferência) — Função *wrapper* que apenas repassa os parâmetros para `FUN_100b8d85`.

## 2. Parâmetros
| Ordem | Tipo (Ghidra) | Nome Sugerido | Observação |
|-------|---------------|---------------|------------|
| 1     | `undefined4`  | `param_1`     | Passado diretamente para `FUN_100b8d85`. |
| 2     | `undefined4`  | `param_2`     | Passado diretamente para `FUN_100b8d85`. |

*Tipos reais desconhecidos; `undefined4` indica registrador/stack de 32 bits.*

## 3. Passo a Passo
1. Recebe `param_1` e `param_2`.
2. Chama `FUN_100b8d85(param_1, param_2)`.
3. Retorna ao chamador (sem processar valor de retorno de `FUN_100b8d85`, que é `void`).

## 4. Globais / Estruturas (Offsets)
*Nenhum acesso a globais ou estruturas identificado no corpo da função.*

## 5. Chamadas Importantes
| Endereço | Função | Convenção | Observação |
|----------|--------|-----------|------------|
| `0x100b8d85` | `FUN_100b8d85` | Provavelmente `__cdecl` / `__stdcall` (Blitz3D) | Função alvo do *wrapper*; recebe os mesmos dois parâmetros. |

## 6. Pseudocódigo Limpo
```c
void Wrapper_FUN_100b8d85(undefined4 param_1, undefined4 param_2)
{
    FUN_100b8d85(param_1, param_2);
}
```