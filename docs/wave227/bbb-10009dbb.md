# Relatório de Função Decompilada

## Nome provável
`DestroyObject` / `FinalizeObject` (inferência) — método de finalização/destruição de objeto com vtable.

## Parâmetros
- `param_1` (`int *`): ponteiro para objeto/estrutura cujo primeiro campo é a vtable (ou ponteiro para tabela de métodos virtuais).

## Passo a passo
1. Lê o primeiro campo do objeto (`*param_1`), interpretado como ponteiro para vtable.
2. Desloca 8 bytes na vtable (terceiro slot, assumindo slots de 4 bytes) e invoca o método virtual ali armazenado, sem argumentos.
3. Chama `FUN_10046b10()` (função global sem parâmetros, provavelmente limpeza de recursos/estado global).
4. Retorna `void`.

## Globais/estruturas (offsets)
- Offset `0` do objeto (`*param_1`): ponteiro para vtable (inferência).
- Offset `8` dentro da vtable: slot do método virtual invocado (terceiro método, índices 0/4/8) (inferência).
- `FUN_10046b10`: função global auxiliar, sem parâmetros conhecidos (inferência: rotina de limpeza/finalização).

## Chamadas importantes
- Método virtual no slot `+8` da vtable do objeto (nome desconhecido).
- `FUN_10046b10()` — chamada global de finalização/limpeza (inferência).

## Pseudocódigo limpo
```c
void DestroyObject(int *obj)
{
    // chama o 3º método virtual do objeto (offset 8 na vtable)
    obj->vtable[2]();   // inferência de indexação

    // limpeza global de recursos/estado
    FUN_10046b10();
}
```