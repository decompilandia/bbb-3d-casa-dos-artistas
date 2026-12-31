# Relatório de decompilação — `FUN_100c0f5d`

## Nome provável

`png_handle_pCAL` (manipulador do chunk `pCAL` do PNG, provavelmente da libpng embutida) — **inferência**.

## Assinatura / parâmetros

```c
void FUN_100c0f5d(int param_1, int param_2, int param_3)
```

- `param_1`: ponteiro para a estrutura principal do PNG (`png_ptr`) — **inferência**.
- `param_2`: ponteiro para a estrutura de informações (`info_ptr`), pode ser nulo — **inferência**.
- `param_3`: tamanho do chunk `pCAL` em bytes.

## Estruturas e offsets relevantes

- `param_1 + 0x68`: campo de modo/flags da estrutura PNG (`mode`), `uint32` — **inferência**.
  - bit `0x01`: IHDR já foi recebido (`PNG_HAVE_IHDR`).
  - bit `0x04`: IDAT já foi recebido (`PNG_HAVE_IDAT`).
- `param_2 + 8`: campo `valid` da estrutura de informações, `uint32` — **inferência**.
  - byte em `param_2 + 9`, máscara `0x04`, corresponde ao bit `0x400` (`PNG_INFO_pCAL`).
- Buffer temporário alocado com `param_3 + 1` bytes.
- `pcVar4[param_3] = '\0'`: terminador adicionado ao final dos dados do chunk.

## Chamadas importantes

- `FUN_100bf750`: erro fatal (`png_error`) — **inferência**.
- `FUN_100bf773`: aviso (`png_warning`) — **inferência**.
- `FUN_100b8d4f`: alocação (`png_malloc`).
- `FUN_100bf911`: leitura dos dados do chunk (`png_crc_read`).
- `FUN_100bf935`: finalização/verificação CRC (`png_crc_finish`).
- `FUN_100bf8db`: leitura de inteiro de 4 bytes (`png_get_uint_32`) — **inferência**.
- `FUN_100c47e1`: registro dos dados pCAL na estrutura de informações (`png_set_pCAL`) — **inferência**.
- `FUN_100b8d85`: liberação de memória (`png_free`).

## Passo a passo

1. Verifica se o IHDR já foi recebido (`param_1 + 0x68 & 1`).
   - Se não, emite erro fatal: `"Missing IHDR before pCAL"`.
2. Se o IDAT já foi recebido (`param_1 + 0x68 & 4`):
   - emite aviso `"Invalid pCAL after IDAT"`;
   - finaliza o CRC;
   - retorna.
3. Se `param_2` não for nulo e o bit `PNG_INFO_pCAL` já estiver marcado:
   - emite aviso `"Duplicate pCAL chunk"`;
   - finaliza o CRC;
   - retorna.
4. Aloca buffer de `param_3 + 1` bytes.
5. Lê `param_3` bytes do chunk para o buffer.
6. Finaliza/verifica o CRC; se falhar, libera o buffer e retorna.
7. Adiciona terminador nulo ao final do buffer.
8. Localiza o fim da string de propósito (`purpose`), que é a primeira string terminada em nulo.
9. Verifica se há espaço suficiente para os campos fixos após o propósito.
10. Lê:
    - `X0` em 4 bytes;
    - `X1` em 4 bytes;
    - tipo da equação (`type`);
    - número de parâmetros (`nparams`).
11. Avança para a string de unidades (`units`).
12. Valida a combinação de `type` e `nparams`:
    - tipo `0`: exige `2` parâmetros;
    - tipo `1`: exige `3` parâmetros;
    - tipo `2`: exige `3` parâmetros;
    - tipo `3`: exige `4` parâmetros;
    - tipo maior que `3`: aviso `"Unrecognized equation type for p..."`.
13. Se a combinação for inválida, emite aviso `"Invalid pCAL parameters for equa..."`.
14. Localiza o fim da string de unidades.
15. Aloca vetor de `nparams` ponteiros para strings.
16. Para cada parâmetro:
    - avança para a próxima string;
    - armazena seu ponteiro;
    - percorre até o terminador nulo;
    - verifica limites do buffer; se exceder, emite `"Invalid pCAL data"`, libera memória e retorna.
17. Chama a função de registro dos dados pCAL com propósito, `X0`, `X1`, tipo, número de parâmetros, unidades e vetor de parâmetros.
18. Libera o buffer principal e o vetor de parâmetros.

## Pseudocódigo limpo

```c
void png_handle_pCAL(png_ptr, info_ptr, length)
{
    if (!(png_ptr->mode & PNG_HAVE_IHDR)) {
        png_error(png_ptr, "Missing IHDR before pCAL");
        /* não retorna */
    }

    if (png_ptr->mode & PNG_HAVE_IDAT) {
        png_warning(png_ptr, "Invalid pCAL after IDAT");
        png_crc_finish(png_ptr, 0);
        return;
    }

    if (info_ptr != NULL && (info_ptr->valid & PNG_INFO_pCAL)) {
        png_warning(png_ptr, "Duplicate pCAL chunk");
        png_crc_finish(png_ptr, 0);
        return;
    }

    buffer = png_malloc(png_ptr, length + 1);
    png_crc_read(png_ptr, buffer, length);

    if (png_crc_finish(png_ptr, 0) != 0) {
        png_free(png_ptr, buffer);
        return;
    }

    buffer[length] = '\0';
    end = buffer + length;

    /* localiza fim da string purpose */
    p = buffer;
    while (*p != '\0')
        p++;

    if (p + 12 < end) {
        X0 = png_get_uint_32(p + 1);
        X1 = png_get_uint_32(p + 5);
        type = p[9];
        nparams = p[10];
        units = p + 11;

        int valid_params =
            (type != 0 || nparams == 2) &&
            (type != 1 || nparams == 3) &&
            (type != 2 || nparams == 3);

        if (valid_params) {
            if (type != 3) {
                if (type > 3)
                    png_warning(png_ptr, "Unrecognized equation type for p...");
            } else {
                if (nparams != 4)
                    valid_params = 0;
            }
        }

        if (!valid_params) {
            png_warning(png_ptr, "Invalid pCAL parameters for equa...");
        } else {
            /* localiza fim da string units */
            q = units;
            while (*q != '\0')
                q++;

            params = png_malloc(png_ptr, nparams * sizeof(char *));

            for (i = 0; i < nparams; i++) {
                q++; /* pula terminador nulo */
                params[i] = q;

                while (*q != '\0') {
                    if (end < q) {
                        png_warning(png_ptr, "Invalid pCAL data");
                        png_free(png_ptr, buffer);
                        png_free(png_ptr, params);
                        return;
                    }
                    q++;
                }

                if (end < q) {
                    png_warning(png_ptr, "Invalid pCAL data");
                    png_free(png_ptr, buffer);
                    png_free(png_ptr, params);
                    return;
                }
            }

            png_set_pCAL(png_ptr, info_ptr,
                         buffer, X0, X1, type, nparams,
                         units, params);

            png_free(png_ptr, buffer);
            png_free(png_ptr, params);
            return;
        }
    } else {
        png_warning(png_ptr, "Invalid pCAL data");
    }

    png_free(png_ptr, buffer);
}
```