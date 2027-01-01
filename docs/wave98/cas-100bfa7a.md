# Relatório de tradução — `FUN_100bfa7a`

## Nome provável (inferência)
Inicialização de estrutura interna e alocação/preenchimento de uma tabela de blocos associada ao objeto recebido.

## Parâmetros
- `param_1`: ponteiro para uma estrutura/objeto de instância (`this`), cujos campos são acessados por offsets.

## Passo a passo
1. Chama a função apontada pelo primeiro ponteiro da tabela referenciada por `param_1 + 4`, passando `param_1`, `1` e `0x40` como argumentos.
2. Armazena o ponteiro retornado em `param_1 + 0x198`.
3. Define o primeiro campo dessa nova estrutura como `FUN_100bfadb`.
4. Zera os campos nos offsets `0x2c`, `0x30`, `0x34` e `0x38` da mesma estrutura.
5. Lê um contador em `param_1 + 0x24`.
6. Aloca `contador << 8` bytes (equivalente a `contador * 0x40` inteiros de 4 bytes) por meio da mesma função de alocação.
7. Armazena esse ponteiro em `param_1 + 0x8c`.
8. Para cada bloco de `0x40` inteiros, preenche todos os valores com `0xffffffff` (`-1`).
9. Retorna sem valor.

## Globais / estruturas e offsets
- `param_1 + 0x04`: ponteiro para tabela de funções/allocator usado para alocação (inferência).
- `param_1 + 0x24`: contador de blocos a alocar/inicializar.
- `param_1 + 0x8c`: ponteiro para a tabela/blocos alocados.
- `param_1 + 0x198`: ponteiro para estrutura auxiliar de `0x40` bytes.
- Estrutura em `param_1 + 0x198`:
  - offset `0x00`: ponteiro de função/callback, definido como `FUN_100bfadb`.
  - offset `0x2c`: zerado.
  - offset `0x30`: zerado.
  - offset `0x34`: zerado.
  - offset `0x38`: zerado.
- Blocos da tabela em `param_1 + 0x8c`:
  - tamanho de cada bloco: `0x40` inteiros (`0x100` bytes).
  - valor inicial de cada inteiro: `0xffffffff`.

## Chamadas importantes
- Allocator/função virtual obtida via `**(param_1 + 4)`:
  - chamada com `(param_1, 1, 0x40)`;
  - chamada com `(param_1, 1, *(param_1 + 0x24) << 8)`.
- `FUN_100bfadb`: não é chamada aqui; seu endereço é armazenado como callback/ponteiro de função na estrutura auxiliar.

## Pseudocódigo limpo
```c
void FUN_100bfa7a(void *param_1)
{
    Obj *o = param_1;

    uint32_t *aux = alloc_via_vtable(o, 1, 0x40);
    o->field_198 = aux;

    aux[0] = (uint32_t)FUN_100bfadb;
    aux[0x0B] = 0;
    aux[0x0C] = 0;
    aux[0x0D] = 0;
    aux[0x0E] = 0;

    int count = o->field_24;

    uint32_t *table = alloc_via_vtable(o, 1, count << 8);
    o->field_8C = table;

    for (int i = 0; i < count; i++) {
        for (int j = 0; j < 0x40; j++) {
            table[i * 0x40 + j] = 0xFFFFFFFF;
        }
    }
}
```