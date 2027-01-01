# Relatório de tradução — `FUN_100c36ef`

## Nome provável
`InicializarBlocoTabelas0x580` *(inferência)* — função que aloca e inicializa um bloco de `0x580` bytes com várias sub-tabelas. O nome original não é recuperável do decompilado.

## Parâmetros
- `param_1`: ponteiro para uma estrutura/objeto *(inferência)* que contém:
  - em `+0x04`: ponteiro para tabela de métodos/allocator *(inferência)*;
  - em `+0x120`: campo que recebe um ponteiro para a subárea `+0x100` do bloco alocado.

## Passo a passo
1. Aloca `0x580` bytes chamando o método virtual no primeiro slot da tabela apontada por `*(param_1 + 0x04)`, com argumentos `(param_1, 1, 0x580)` *(inferência: alocador)*.
2. Armazena em `*(param_1 + 0x120)` o endereço `_Dst + 0x100`.
3. Zera os primeiros `0x100` bytes do bloco.
4. Preenche os bytes de `_Dst + 0x100` até `_Dst + 0x1FF` com os valores `0..255`.
5. Preenche `0x60` DWORDs, de `_Dst + 0x200` até `_Dst + 0x37F`, com `0xFFFFFFFF`.
6. Zera `0x180` bytes de `_Dst + 0x380` até `_Dst + 0x4FF`.
7. Chama `FUN_10076400(dest = _Dst + 0x500, src = *(param_1 + 0x120), size = 0x80)`, copiando `0x80` bytes da área `+0x100` para a área `+0x500` *(inferência: cópia/memcpy)*.
8. Retorna.

## Globais / estruturas (offsets)
- `param_1 + 0x04`: ponteiro para tabela de métodos/allocator *(inferência)*.
- `param_1 + 0x120`: campo que recebe ponteiro para `_Dst + 0x100`.
- Layout do bloco alocado:
  - `+0x000`, tamanho `0x100`: zeros.
  - `+0x100`, tamanho `0x100`: bytes `0..255`.
  - `+0x200`, tamanho `0x180` (`0x60` DWORDs): `0xFFFFFFFF`.
  - `+0x380`, tamanho `0x180`: zeros.
  - `+0x500`, tamanho `0x80`: cópia dos primeiros `0x80` bytes da área `+0x100`.
  - Total: `0x580` bytes.
- Nenhuma global explícita além das funções chamadas.

## Chamadas importantes
- Método virtual de alocação em `param_1 + 0x04`, primeiro slot: `(param_1, 1, 0x580)`.
- `_memset` para zerar áreas `+0x000` e `+0x380`.
- `FUN_10076400(_Dst + 0x500, *(param_1 + 0x120), 0x80)` *(inferência: transferência/cópia de 0x80 bytes)*.

## Pseudocódigo limpo
```c
void FUN_100c36ef(void *param_1) // param_1: estrutura/objeto (inferência)
{
    void *block = AllocViaVTable(param_1, 1, 0x580); // inferência

    *(void **)((char *)param_1 + 0x120) = (char *)block + 0x100;

    memset(block, 0, 0x100);

    for (int i = 0; i < 0x100; i++) {
        ((unsigned char *)block)[0x100 + i] = (unsigned char)i;
    }

    unsigned int *p = (unsigned int *)((char *)block + 0x200);
    for (int i = 0x60; i != 0; i--) {
        *p++ = 0xFFFFFFFF;
    }

    memset((char *)block + 0x380, 0, 0x180);

    FUN_10076400((char *)block + 0x500,
                 *(void **)((char *)param_1 + 0x120),
                 0x80);
}
```