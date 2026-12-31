# Relatório de Função Decompilada

## Nome provável
`strncat` (concatenação de string com limite de tamanho) — função da biblioteca C padrão (MSVC 1998). No contexto do jogo Blitz3D/BBB3D, provavelmente usada internamente para manipulação de strings de assets, nomes de arquivos ou mensagens.

## Parâmetros
| Parâmetro | Tipo | Descrição |
|-----------|------|-----------|
| `_Dest` | `char *` | String de destino (buffer onde será concatenado) |
| `_Source` | `char *` | String de origem a ser anexada |
| `_Count` | `size_t` | Número máximo de caracteres a copiar de `_Source` |

**Retorno:** `char *` — ponteiro para `_Dest`.

## Passo a passo

1. **Verificação inicial:** Se `_Count == 0`, retorna `_Dest` imediatamente sem modificar nada.
2. **Busca do terminador nulo em `_Dest`:** Avança pelo buffer de destino até encontrar o `'\0'` final, usando leitura alinhada a 4 bytes (word) para acelerar a busca. A técnica de "null-byte detection" (`(x ^ 0xFFFFFFFF ^ (x + 0x7EFEFEFF)) & 0x81010100`) identifica qual byte dentro da word é zero.
3. **Cópia de `_Source` para o final de `_Dest`:**
   - Se `_Source` não estiver alinhado a 4 bytes, copia byte a byte até alinhar (ou até esgotar `_Count` ou encontrar `'\0'`).
   - Copia em blocos de 4 bytes (word) enquanto houver `_Count` suficiente e não encontrar terminador nulo.
   - Ao encontrar um `'\0'` dentro de uma word, copia apenas os bytes válidos e retorna.
   - Copia os bytes restantes (`_Count & 3`) um a um.
4. **Terminação:** Garante que `_Dest` termine com `'\0'` (escreve `0` no final quando `_Count` se esgota sem encontrar terminador em `_Source`).

## Globais / Estruturas (offsets)
Nenhuma global específica do jogo identificada. A função é puramente de biblioteca padrão, operando apenas sobre os parâmetros recebidos. Não há acesso a estruturas do jogo nem offsets de memória global.

## Chamadas importantes
Nenhuma chamada externa. A função é autocontida (implementação inline de `strncat` otimizada para MSVC 1998).

## Pseudocódigo limpo

```c
char *strncat(char *dest, const char *src, size_t count) {
    if (count == 0) return dest;

    // 1. Encontrar o '\0' final de dest
    char *p = dest;
    // avanço byte a byte até alinhamento
    while (((uintptr_t)p & 3) != 0) {
        if (*p == '\0') goto found_null;
        p++;
    }
    // avanço por words
    while (1) {
        uint32_t w = *(uint32_t *)p;
        if (has_null_byte(w)) {
            // determinar qual byte é o nulo
            if ((w & 0xFF) == 0) { p += 0; break; }
            if ((w & 0xFF00) == 0) { p += 1; break; }
            if ((w & 0xFF0000) == 0) { p += 2; break; }
            if ((w & 0xFF000000) == 0) { p += 3; break; }
        }
        p += 4;
    }
found_null:

    // 2. Copiar até count bytes de src
    // alinhar src
    while (((uintptr_t)src & 3) != 0 && count > 0) {
        char c = *src++;
        *p++ = c;
        if (c == '\0') return dest;
        count--;
        if (count == 0) goto terminate;
    }

    size_t words = count >> 2;
    for (; words > 0; words--) {
        uint32_t w = *(uint32_t *)src;
        src += 4;
        if (has_null_byte(w)) {
            // copiar bytes válidos e terminar
            if ((w & 0xFF) == 0) { *p = (char)w; return dest; }
            if ((w & 0xFF00) == 0) { *(uint16_t *)p = (uint16_t)w; return dest; }
            if ((w & 0xFF0000) == 0) {
                *(uint16_t *)p = (uint16_t)w;
                p[2] = '\0';
                return dest;
            }
            if ((w & 0xFF000000) == 0) { *(uint32_t *)p = w; return dest; }
        }
        *(uint32_t *)p = w;
        p += 4;
    }

    // bytes restantes
    for (count &= 3; count > 0; count--) {
        char c = *src++;
        *p++ = c;
        if (c == '\0') return dest;
    }

terminate:
    *p = '\0';
    return dest;
}
```

> **Nota:** `has_null_byte(x)` = `((x ^ 0xFFFFFFFF ^ (x + 0x7EFEFEFF)) & 0x81010100) != 0`. Esta é uma otimização clássica de MSVC para detectar byte nulo em uma word de 32 bits sem branches por byte.

> **Inferência:** A presença desta função de biblioteca no binário indica uso de strings C padrão (null-terminated) no engine, provavelmente para nomes de arquivos, mensagens de debug ou strings de interface. Não é código específico do jogo, mas sim runtime MSVC 1998 linkado estaticamente.