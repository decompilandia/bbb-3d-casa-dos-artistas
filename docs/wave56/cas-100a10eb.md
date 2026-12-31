# Relatório de função `FUN_100a10eb`

## Nome provável (inferência)
`ResizeInlineBlock` / redimensionador de bloco inline com tamanho em byte.  
A função altera um campo de tamanho (`*param_3`) e ajusta contadores de espaço livre por página; não há chamada externa identificável.

## Assinatura observada
```c
undefined4 FUN_100a10eb(int param_1, int *param_2, byte *param_3, uint param_4)
```

## Parâmetros
- `param_1`: ponteiro para contexto/arena de alocação (inferência).
- `param_2`: ponteiro para cabeçalho de bloco/objeto (`int *`), com campos em offsets `+0x00`, `+0x04` e área útil a partir de `+0x08` (inferência).
- `param_3`: ponteiro para o byte de tamanho atual do bloco/objeto.
- `param_4`: novo tamanho solicitado, em bytes.

## Retorno
- `1`: redimensionamento aplicado com sucesso.
- `0`: sem alteração, tamanho igual, crescimento inválido ou bytes de extensão não estão zerados.

## Passo a passo
1. Lê o tamanho atual em `uVar6 = *param_3`.
2. Calcula `piVar2`, ponteiro para um registro de 8 bytes associado à página do bloco:
   - base da tabela: `param_1 + 0x18`;
   - índice: `((int)param_2 - *(int *)(param_1 + 0x10)) >> 12`;
   - cada entrada tem 2 `int`: contador de bytes livres em `+0x00` e estado/flag em `+0x04`.
3. Se `param_4 < uVar6` (encolhimento):
   - define `*param_3 = param_4`;
   - aumenta o contador de bytes livres da página em `uVar6 - param_4`;
   - define `piVar2[1] = 0xf1`.
4. Se `param_4 == uVar6`: retorna `0`.
5. Se `param_4 > uVar6` (crescimento):
   - calcula `pbVar1 = param_3 + param_4` (novo fim lógico);
   - valida limites: se `param_2 + 0x3e < pbVar1`, retorna `0`;
   - exige que todos os bytes entre `param_3 + uVar6` e `pbVar1` sejam `0`; se houver byte não zero, retorna `0`;
   - define `*param_3 = param_4`;
   - se o ponteiro armazenado em `*param_2` estiver dentro da região redimensionada:
     - se ainda houver espaço até `param_2 + 0x3e`, move `*param_2` para `pbVar1` e conta zeros consecutivos a partir de `pbVar1`, salvando em `param_2[1]`;
     - caso contrário, reinicia `*param_2 = param_2 + 2` e `param_2[1] = 0`;
   - diminui o contador de bytes livres da página em `param_4 - uVar6` (via `*piVar2 += uVar6 - param_4`).
6. Retorna `1`.

## Estruturas e offsets observados
### Contexto `param_1`
- `+0x10`: `int` base usada para calcular o índice de página do bloco.
- `+0x18`: início da tabela de registros por página; cada registro tem 8 bytes.

### Registro de página (`piVar2`, 8 bytes)
- `+0x00`: contador de bytes livres/ajustáveis da página.
- `+0x04`: estado/flag; recebe `0xf1` no encolhimento.

### Cabeçalho `param_2`
- `+0x00`: `int` interpretado como ponteiro `byte *`, possivelmente cursor/fim de dados.
- `+0x04`: `int` contador de zeros consecutivos associado ao ponteiro acima.
- `+0x08` em diante: área útil do bloco (inferência).
- Limite usado para validação: `param_2 + 0x3e` (62 `int`s após o início do cabeçalho).

### Campo de tamanho
- `param_3`: byte de tamanho atual.
- `param_4`: novo tamanho em bytes.

## Chamadas importantes
- Nenhuma chamada de função externa no trecho decompilado.
- Operações relevantes: aritmética de ponteiros, validação de limites e atualização de contadores.

## Pseudocódigo limpo
```c
int resize_inline_block(void *arena, int *header, unsigned char *size_ptr, unsigned int new_size)
{
    unsigned int old_size = *size_ptr;

    int *page_rec = (int *)((char *)arena + 0x18 +
        (((int)header - *(int *)((char *)arena + 0x10)) >> 12) * 8);

    if (new_size < old_size) {
        *size_ptr = (unsigned char)new_size;
        page_rec[0] += (int)(old_size - new_size);
        page_rec[1] = 0xf1;
        return 1;
    }

    if (new_size == old_size) {
        return 0;
    }

    unsigned char *new_end = size_ptr + new_size;

    /* limite da área útil do bloco */
    if ((unsigned char *)(header + 0x3e) < new_end) {
        return 0;
    }

    /* bytes novos devem estar zerados */
    unsigned char *p = size_ptr + old_size;
    while (p < new_end && *p == 0) {
        p++;
    }
    if (p != new_end) {
        return 0;
    }

    *size_ptr = (unsigned char)new_size;

    /* atualiza cursor armazenado no cabeçalho, se necessário */
    if ((unsigned char *)header[0] >= size_ptr &&
        (unsigned char *)header[0] < new_end) {

        if (new_end < (unsigned char *)(header + 0x3e)) {
            int zeros = 0;
            header[0] = (int)new_end;
            unsigned char b = *new_end;
            while (b == 0) {
                zeros++;
                b = new_end[zeros];
            }
            header[1] = zeros;
        } else {
            header[1] = 0;
            header[0] = (int)(header + 2);
        }
    }

    page_rec[0] += (int)(old_size - new_size); /* negativo no crescimento */
    return 1;
}
```