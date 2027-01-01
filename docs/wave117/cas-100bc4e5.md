# Relatório de tradução — `FUN_100bc4e5`

## Nome provável (inferência)
`InitBufferedStructure_100bc4e5` — inicializador de um bloco de `0x580` bytes associado ao objeto recebido em `param_1`. O nome exato da estrutura não é determinável pelo trecho fornecido.

## Assinatura provável
```c
void InitBufferedStructure_100bc4e5(void *obj); // inferência
```

## Parâmetros
- `param_1` (`int` no decompilado): ponteiro para um objeto/estrutura que possui vtable e um campo em `+0x120` (inferência).

## Variáveis locais
- `_Dst`: ponteiro para o bloco recém-alocado de `0x580` bytes.
- `iVar1`: contador temporário.
- `puVar2`: ponteiro para preenchimento de dwords em `+0x200`.

## Passo a passo
1. Obtém um alocador pela vtable do objeto: `param_1 + 0x04` aponta para a vtable e a primeira entrada é chamada com `(param_1, 1, 0x580)` (inferência).
2. Armazena em `param_1 + 0x120` o endereço `_Dst + 0x100`.
3. Zera os primeiros `0x100` bytes do bloco.
4. Preenche os bytes de `_Dst + 0x100` com a sequência `0, 1, 2, ..., 255`.
5. Preenche `0x60` dwords em `_Dst + 0x200` com `-1` (`0xFFFFFFFF`), totalizando `0x180` bytes.
6. Zera `0x180` bytes em `_Dst + 0x380`.
7. Chama `FUN_10099c40(_Dst + 0x500, *(param_1 + 0x120), 0x80)`, usando como origem o ponteiro armazenado em `param_1 + 0x120`.

## Estruturas / offsets
- `param_1 + 0x04`: ponteiro para vtable (inferência).
- `vtable + 0x00`: função de alocação/criação usada para obter `_Dst` (inferência).
- `param_1 + 0x120`: campo que recebe `_Dst + 0x100` (inferência: ponteiro para tabela de identidade).
- Bloco alocado de `0x580` bytes:
  - `+0x000`, tamanho `0x100`: zerado.
  - `+0x100`, tamanho `0x100`: identidade `0..255`.
  - `+0x200`, tamanho `0x180`: `0x60` dwords com valor `-1`.
  - `+0x380`, tamanho `0x180`: zerado.
  - `+0x500`, tamanho `0x80`: preenchido por `FUN_10099c40`.

## Chamadas importantes
- Alocador via vtable: `(*(code **) **(param_1 + 4))(param_1, 1, 0x580)`.
- `_memset(_Dst, 0, 0x100)`.
- `_memset(_Dst + 0x380, 0, 0x180)`.
- `FUN_10099c40(_Dst + 0x500, *(param_1 + 0x120), 0x80)` — semântica exata não determinada pelo trecho; inferência: copia ou transforma `0x80` bytes da tabela de identidade.

## Pseudocódigo limpo
```c
void InitBufferedStructure_100bc4e5(void *obj) // inferência
{
    void *buf = ((void *(*)(void *, int, int))obj->vtable[0])(obj, 1, 0x580); // inferência

    obj->field_0x120 = (void *)((char *)buf + 0x100);

    memset(buf, 0, 0x100);

    for (int i = 0; i < 0x100; i++) {
        ((unsigned char *)buf)[0x100 + i] = (unsigned char)i;
    }

    unsigned int *p = (unsigned int *)((char *)buf + 0x200);
    for (int i = 0x60; i != 0; i--) {
        *p++ = 0xFFFFFFFF;
    }

    memset((char *)buf + 0x380, 0, 0x180);

    FUN_10099c40((char *)buf + 0x500, obj->field_0x120, 0x80);
}
```