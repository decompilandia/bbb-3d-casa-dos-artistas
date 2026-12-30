# Relatório de engenharia reversa — `FUN_1006c8aa`

## Nome provável
**`mbrtowc` / `_mbrtowc_l`** — conversão de próximo caractere multibyte para caractere largo (`wchar_t`/`ushort`), com estado de conversão (`mbstate_t`) e suporte a locale.  
*Inferência:* assinatura, retornos `-2/-1`, `errno=EILSEQ (42)` e uso de tabela de lead bytes são compatíveis com `mbrtowc`.

## Assinatura inferida
```c
size_t FUN_1006c8aa(
    ushort      *pwc,      // saída: caractere largo
    byte        *s,        // entrada: bytes multibyte
    uint         n,        // quantidade de bytes disponíveis em s
    byte        *ps,       // estado mbstate_t (4 bytes)
    int         *locale    // locale opcional; pode ser NULL
);
```

## Retorno
- `0` — entrada nula/vazia ou caractere nulo.
- `1` — consumiu 1 byte (caractere single-byte ou locale sem multibyte).
- `DAT_100e5490` (provavelmente `2`) — consumiu sequência multibyte completa.
- `0xfffffffe` (`-2`) — sequência incompleta; estado salvo em `ps`, precisa de mais bytes.
- `0xffffffff` (`-1`) — sequência inválida; `errno` recebe `0x2a` (`EILSEQ`).

## Parâmetros
- `param_1` (`pwc`): destino do caractere largo; pode ser `NULL` se só se quiser contar bytes.
- `param_2` (`s`): ponteiro para bytes de entrada.
- `param_3` (`n`): tamanho disponível da entrada.
- `param_4` (`ps`): estado de conversão multibyte (`mbstate_t`), 4 bytes.
- `param_5` (`locale`): ponteiro para estrutura de locale; se `NULL`, usa globais padrão.

## Passo a passo
1. Se `s == NULL` ou `n == 0`, retorna `0`.
2. Lê `b = s[0]`.
3. Se `b == 0`, grava `*pwc = 0` (se `pwc != NULL`) e retorna `0`.
4. Seleciona locale:
   - Se `param_5 != NULL`: `iVar2 = param_5[1]` (codepage), `iVar4 = param_5[0]` (flag multibyte).
   - Senão: `iVar2 = DAT_100fe7f8`, `iVar4 = DAT_100fe7e8`.
5. Se `iVar4 == 0`, locale não usa multibyte: grava `b` em `*pwc` e retorna `1`.
6. Se estado `ps` está vazio (`*(int*)ps == 0`):
   - Consulta tabela de lead bytes `PTR_DAT_100e549c[b*2+1] & 0x80`.
   - Se não for lead byte: tenta converter 1 byte via função apontada por `DAT_100d10f4`; se sucesso retorna `1`.
   - Se for lead byte:
     - Se `n < DAT_100e5490`: salva `b` em `ps[0]` e retorna `-2` (incompleto).
     - Se `DAT_100e5490 > 1` e conversão de `DAT_100e5490` bytes de `s` funciona, retorna `DAT_100e5490`.
     - Se `s[1] != 0`, retorna `DAT_100e5490` (comportamento ambíguo/inferido).
     - Caso contrário, limpa `ps` e segue para erro.
7. Se estado `ps` já tem byte pendente:
   - Grava `ps[1] = b`.
   - Se `DAT_100e5490 > 1` e conversão de 2 bytes de `ps` funciona: limpa `ps` e retorna `DAT_100e5490`.
   - Limpa `ps`.
8. Obtém ponteiro para `errno` via `FUN_1007ab41`, grava `0x2a` (`EILSEQ`) e retorna `-1`.

## Globais / estruturas / offsets

| Símbodo Ghidra | Uso inferido |
|---|---|
| `DAT_100fe7f8` | codepage padrão |
| `DAT_100fe7e8` | flag padrão de locale multibyte |
| `DAT_100e5490` | máximo de bytes por caractere (`MB_CUR_MAX`, provável `2`) |
| `PTR_DAT_100e549c` | tabela de classificação de bytes; acesso `[b*2+1]`, bit `0x80` indica lead byte |
| `DAT_100d10f4` | ponteiro para função de conversão (provável `MultiByteToWideChar`) |
| `FUN_1007ab41` | retorna ponteiro para `errno` |

Estrutura `param_5` (locale inferida):
- offset `0`: `int mb_flag` — indica se locale usa multibyte.
- offset `4`: `int codepage` — codepage usado na conversão.

Estrutura `param_4` (`mbstate_t` inferida):
- 4 bytes.
- `*(int*)ps == 0`: sem byte pendente.
- `ps[0]`: lead byte pendente.
- `ps[1]`: segundo byte recebido no estado pendente.

## Chamadas importantes
- `DAT_100d10f4(...)` — conversão multibyte → wide; chamada com:
  - arg1: codepage (`iVar2`)
  - arg2: flags `9` (provável `MB_PRECOMPOSED | MB_ERR_INVALID_CHARS`, inferência)
  - arg3: ponteiro de entrada
  - arg4: quantidade de bytes
  - arg5: saída `ushort*`
  - arg6: `pwc != NULL`
- `FUN_1007ab41()` — obtém `&errno`; grava `0x2a` (`EILSEQ`).

## Pseudocódigo limpo
```c
size_t mbrtowc_like(
    ushort *pwc,
    const byte *s,
    uint n,
    byte *ps,
    int *locale)
{
    if (s == NULL || n == 0)
        return 0;

    byte b = s[0];
    if (b == 0) {
        if (pwc != NULL)
            *pwc = 0;
        return 0;
    }

    int mb_flag;
    uint codepage;

    if (locale != NULL) {
        mb_flag  = locale[0];
        codepage = locale[1];
    } else {
        mb_flag  = DAT_100fe7e8;
        codepage = DAT_100fe7f8;
    }

    // Locale sem multibyte: 1 byte = 1 wchar.
    if (mb_flag == 0) {
        if (pwc != NULL)
            *pwc = b;
        return 1;
    }

    // Estado vazio: processa novo caractere.
    if (*(int *)ps == 0) {
        // Tabela de lead bytes.
        if ((PTR_DAT_100e549c[b * 2 + 1] & 0x80) == 0) {
            if (CONVERT(codepage, 9, s, 1, pwc, pwc != NULL) != 0)
                return 1;
        } else {
            // Lead byte: precisa de mais bytes.
            if (n < DAT_100e5490) {
                ps[0] = b;
                return (size_t)-2;
            }

            if (DAT_100e5490 > 1 &&
                CONVERT(codepage, 9, s, DAT_100e5490, pwc, pwc != NULL) != 0) {
                return DAT_100e5490;
            }

            // Comportamento ambíguo no binário: se o próximo byte não for nulo,
            // considera a sequência consumida mesmo com falha da conversão.
            if (s[1] != 0)
                return DAT_100e5490;

            memset(ps, 0, 4);
        }
    } else {
        // Estado com lead byte pendente.
        ps[1] = b;

        if (DAT_100e5490 > 1 &&
            CONVERT(codepage, 9, ps, 2, pwc, pwc != NULL) != 0) {
            memset(ps, 0, 4);
            return DAT_100e5490;
        }

        memset(ps, 0, 4);
    }

    // Sequência inválida.
    int *errno_ptr = FUN_1007ab41();
    *errno_ptr = 0x2a; // EILSEQ, inferência
    return (size_t)-1;
}
```

## Observações / inferências
- A função é fortemente compatível com `mbrtowc`, incluindo retorno `-2` para sequência incompleta e `-1` com `errno=EILSEQ`.
- `param_5` é tratado como locale simplificado: `[0]` flag multibyte, `[1]` codepage.
- `PTR_DAT_100e549c[b*2+1] & 0x80` identifica lead byte em tabela de classificação.
- O ramo `if (s[1] != 0) return DAT_100e5490;` é estranho e pode ser artefato/otimização do compilador ou validação implícita; marcado como ambíguo.
- Valores exatos de globais (`DAT_100e5490 = 2`, etc.) são inferidos pelo contexto, não confirmados pelo snippet.