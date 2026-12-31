# Relatório de tradução — `FUN_100b9f0f`

## Nome provável

`png_handle_sCAL` — tratador do chunk PNG `sCAL` (dimensões físicas escaladas).  
Inferência baseada nas mensagens `"Missing IHDR before sCAL"`, `"Invalid sCAL data"`, `"malformed width string in sCAL chunk"` e `"malformed height string in sCAL chunk"`.

## Assinatura provável

```c
void png_handle_sCAL(png_structp png_ptr,   // param_1
                     png_infop info_ptr,    // param_2
                     png_uint_32 length);   // param_3, tratado como tamanho apesar da tipagem char* do decompilador
```

## Parâmetros

| Parâmetro | Uso no decompilado | Interpretação |
|---|---|---|
| `param_1` (`char *`) | `png_ptr` | Estrutura principal do PNG. Offset `+0x68` contém flags de modo. |
| `param_2` (`int`) | `info_ptr` | Estrutura de informações do PNG. Offset `+9` contém flags de validade. |
| `param_3` (`char *`) | `length` | Usado como tamanho do chunk: alocação `length + 1`, leitura de `length` bytes, comparações com `buffer + length`. |

## Passo a passo

1. Verifica se o IHDR já foi lido:
   - Testa `png_ptr->mode & 1` em `*(uint *)(param_1 + 0x68)`.
   - Se não houver IHDR, chama `FUN_100b8534` com `"Missing IHDR before sCAL"` (provável `png_error`, fatal).

2. Verifica condições de descarte do chunk:
   - `png_ptr->mode & 4` (provável `PNG_HAVE_IDAT`, offset `+0x68`);
   - ou `info_ptr != NULL` e `info_ptr->valid & 0x40` (provável `PNG_INFO_sCAL`, offset `+9`).
   - Nesse caso chama uma função de aviso/controle (`FUN_100b8557`), finaliza o CRC com `FUN_100b8719(png_ptr, length)` e retorna.

3. Aloca buffer para o chunk:
   - `buffer = FUN_100b1aa8(png_ptr, length + 1)` (provável `png_malloc`).

4. Lê o conteúdo do chunk:
   - `FUN_100b86f5(png_ptr, buffer, length)` (provável `png_crc_read`).

5. Finaliza/verifica CRC:
   - `crc_result = FUN_100b8719(png_ptr, 0)` (provável `png_crc_finish(png_ptr, 0)`).
   - Se `crc_result != 0`, libera `buffer` com `FUN_100b1ade` e retorna.

6. Termina o buffer com `'\0'`:
   - `buffer[length] = '\0'`.

7. Converte a largura:
   - `width = strtod(buffer + 1, &endptr)` via `FUN_1009e18f`.
   - O byte `buffer[0]` é o especificador de unidade.
   - Se `*endptr != '\0'`, marca erro `"malformed width string in sCAL chunk"`.

8. Se a largura foi válida, localiza o início da altura:
   - Percorre `buffer` até o primeiro `'\0'` (fim da largura).
   - Avança um byte para o início da string da altura.

9. Converte a altura:
   - `height = strtod(height_ptr, &endptr)`.
   - Se `*endptr != '\0'`, marca erro `"malformed height string in sCAL chunk"`.

10. Valida os dados:
    - `height_ptr <= buffer + length`;
    - `width > 0.0` (global `_DAT_10100650`, provável `0.0`);
    - `height > 0.0`.
    - Se válido, chama `FUN_100bd6d5(png_ptr, info_ptr, (int)buffer[0], width, height)` (provável `png_set_sCAL`), libera `buffer` e retorna.
    - Caso contrário, avisa `"Invalid sCAL data"`, libera `buffer` e retorna.

11. Nos caminhos de string malformada, chama a função de aviso com a mensagem correspondente.  
    Observação: o decompilado não mostra liberação explícita de `buffer` nesses caminhos; pode ser omissão/otimização do decompilador (inferência).

## Globais e estruturas (offsets observados)

| Símbodo/offset | Interpretação |
|---|---|
| `param_1 + 0x68` (`uint`) | Flags de modo do PNG. Bit `1`: provável `PNG_HAVE_IHDR`; bit `4`: provável `PNG_HAVE_IDAT`. |
| `param_2 + 9` (`byte`) | Flags de validade do `info_ptr`. Bit `0x40`: provável `PNG_INFO_sCAL`. |
| `_DAT_10100650` (`double`) | Limite inferior usado para validar largura/altura; provável `0.0`. |
| `buffer[0]` | Especificador de unidade do `sCAL` (1 = metro, 2 = radiano, conforme padrão PNG; inferência). |
| `buffer + 1` | String da largura. |
| Primeiro `'\0'` após `buffer` + 1 byte | Início da string da altura. |

## Chamadas importantes

| Função | Provável papel |
|---|---|
| `FUN_100b8534` | `png_error` (erro fatal), usada para IHDR ausente. |
| `FUN_100b8557` | `png_warning` ou equivalente, usada para avisos. |
| `FUN_100b1aa8` | `png_malloc`, aloca `length + 1`. |
| `FUN_100b86f5` | `png_crc_read`, lê `length` bytes. |
| `FUN_100b8719` | `png_crc_finish`, com `0` ou `length`. |
| `FUN_1009e18f` | `strtod`/conversão string para `double`/`float10`. |
| `FUN_100bd6d5` | `png_set_sCAL` ou armazenamento do `sCAL` em `info_ptr`. |
| `FUN_100b1ade` | `png_free`, libera `buffer`. |

## Pseudocódigo limpo

```c
void png_handle_sCAL(png_structp png_ptr, png_infop info_ptr, png_uint_32 length)
{
    char *buffer;
    char *height_ptr;
    char *endptr;
    double width, height;
    int crc_result;

    /* IHDR obrigatório antes de sCAL */
    if (!(png_ptr->mode & PNG_HAVE_IHDR)) {          /* offset +0x68, bit 1 */
        png_error(png_ptr, "Missing IHDR before sCAL");
        return;
    }

    /* Chunk após IDAT ou sCAL já presente: descarta */
    if ((png_ptr->mode & PNG_HAVE_IDAT) ||           /* offset +0x68, bit 4 */
        (info_ptr != NULL && (info_ptr->valid & PNG_INFO_sCAL))) { /* offset +9, bit 0x40 */
        png_warning(png_ptr, /* mensagem inferida/omitida no decompilado */);
        png_crc_finish(png_ptr, length);
        return;
    }

    buffer = png_malloc(png_ptr, length + 1);
    png_crc_read(png_ptr, buffer, length);

    crc_result = png_crc_finish(png_ptr, 0);
    if (crc_result != 0) {
        png_free(png_ptr, buffer);
        return;
    }

    buffer[length] = '\0';

    endptr = NULL;
    width = strtod(buffer + 1, &endptr);

    if (*endptr != '\0') {
        png_warning(png_ptr, "malformed width string in sCAL chunk");
    } else {
        height_ptr = buffer;
        while (*height_ptr != '\0')
            height_ptr++;
        height_ptr++; /* início da string da altura */

        height = strtod(height_ptr, &endptr);

        if (*endptr != '\0') {
            png_warning(png_ptr, "malformed height string in sCAL chunk");
        } else if (height_ptr <= buffer + length &&
                   width > 0.0 &&
                   height > 0.0) {
            png_set_sCAL(png_ptr, info_ptr, (int)buffer[0], width, height);
            png_free(png_ptr, buffer);
            return;
        } else {
            png_warning(png_ptr, "Invalid sCAL data");
            png_free(png_ptr, buffer);
            return;
        }
    }

    /* Caminho de string malformada: aviso já emitido acima */
    png_warning(png_ptr, /* mensagem já selecionada */);
}
```