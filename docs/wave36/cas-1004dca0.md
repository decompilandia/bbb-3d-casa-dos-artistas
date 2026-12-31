# Relatório de função decompilada

## Nome provável
`BBStr_Copy` / atribuição-construção de string Blitz3D (`BBStr`), possivelmente construtor de cópia ou operador de atribuição. **(inferência)**

## Assinatura observada
```c
void FUN_1004dca0(undefined1 *param_1, undefined1 *param_2)
```
- `param_1`: ponteiro para estrutura de destino (string/objeto).
- `param_2`: ponteiro para estrutura de origem (string/objeto).

## Estrutura inferida (offsets)
| Offset | Tipo | Uso |
|---|---:|---|
| `+0x00` | `byte` | tipo/tag copiado de `param_2` para `param_1` |
| `+0x04` | `void*` / `char*` | ponteiro para buffer de caracteres |
| `+0x08` | `uint` | comprimento da string |
| `+0x0C` | `uint` | campo adicional, provavelmente capacidade/metadado; copiado no caminho de compartilhamento por refcount **(inferência)** |
| `buffer[-1]` | `byte` | refcount do buffer, verificado contra `0xFE` |

## Globais observados
- `DAT_10100440`: limite numérico usado como máximo de cópia/comprimento. **(inferência: max string length ou tamanho de bloco)**
- `DAT_10100444`: sentinel/buffer de string vazia usado quando o ponteiro de dados é `NULL`.

## Passo a passo
1. Se `param_1 == NULL`, retorna.
2. Configura manipulação de exceções (`ExceptionList`, `local_c`, `puStack_8`).
3. Copia o byte de tipo: `*param_1 = *param_2`.
4. Zera os campos do destino:
   - `param_1 + 0x04 = 0`
   - `param_1 + 0x08 = 0`
   - `param_1 + 0x0C = 0`
5. Calcula:
   - `uVar6 = DAT_10100440`
   - `uVar3 = param_2.length`
   - `uVar5 = min(DAT_10100440, param_2.length)`
6. Se `param_1 == param_2`:
   - Se `uVar5 != 0`, chama `FUN_1008ce93()`.
   - Chama `FUN_10002c17()`.
   - Recalcula `uVar3 = param_1.length - uVar5`.
   - Se `uVar3 < uVar6`, ajusta `uVar6 = uVar3`.
   - Se `uVar6 != 0`:
     - `FUN_1009a1d0(data + uVar5, data + uVar5 + uVar6, uVar3 - uVar6)` (movimentação de memória).
     - `iVar1 = param_1.length`
     - Se `FUN_1000229a(iVar1 - uVar6, 0)` for verdadeiro, chama `FUN_10004020(iVar1 - uVar6)`.
   - Chama `FUN_10002c17()`.
   - **Observação:** como os campos foram zerados antes, este ramo aparece efetivamente degenerado no código decompilado; pode ser artefato de decompilação ou tratamento de aliasing original. **(inferência)**
7. Se `param_1 != param_2`:
   - Se `uVar5 != 0` e `uVar5 == uVar3` (origem inteira cabe no limite):
     - Obtém ponteiro de dados da origem, usando `DAT_10100444` se for `NULL`.
     - Se `refcount (buffer[-1]) < 0xFE`:
       - Chama `FUN_10001fd0(1)`.
       - Compartilha o buffer: `param_1.data = param_2.data`.
       - Copia comprimento e campo `+0x0C`.
       - Incrementa `buffer[-1]`.
       - Retorna.
   - Caso contrário, tenta alocar/preparar buffer para `uVar5`:
     - `cVar2 = FUN_1000229a(uVar5, 1)`.
     - Se verdadeiro:
       - Copia `uVar5` bytes da origem para o destino, em blocos de 4 bytes e bytes restantes.
       - Define `param_1.length = uVar5`.
       - Escreve terminador nulo em `param_1.data[uVar5]`.
8. Restaura `ExceptionList` e retorna.

## Chamadas importantes
- `FUN_1008ce93()`: chamada no ramo de aliasing quando `uVar5 != 0`; função exata desconhecida. **(inferência: pode ser exceção, liberação ou sincronização)**
- `FUN_10002c17()`: chamada duas vezes no ramo de aliasing; função exata desconhecida. **(inferência: lock/unlock ou barreira)**
- `FUN_1009a1d0(dest, src, size)`: movimentação de memória, equivalente a `memmove`.
- `FUN_1000229a(size, flag)`: alocação/preparação de buffer; retorna sucesso/booleano. Também usada para redimensionamento no ramo de aliasing.
- `FUN_10004020(ptr)`: liberação/ajuste de buffer. **(inferência)**
- `FUN_10001fd0(1)`: chamada antes do compartilhamento por refcount; função exata desconhecida. **(inferência: sincronização ou ajuste de refcount)**

## Pseudocódigo limpo
```c
void BBStr_Copy(BBStr *dst, const BBStr *src)
{
    if (dst == NULL)
        return;

    // SEH omitido
    dst->type = src->type;
    dst->data = NULL;
    dst->length = 0;
    dst->field_0C = 0;

    uint limit = DAT_10100440;
    uint srcLen = src->length;
    uint n = (srcLen < limit) ? srcLen : limit;

    if (dst == src) {
        // Ramo presente no decompilado; efetivamente degenerado
        // devido ao zeramento anterior dos campos.
        if (n != 0)
            FUN_1008ce93();

        FUN_10002c17();

        uint rest = dst->length - n; // tende a 0 no código decompilado
        if (rest < limit)
            limit = rest;

        if (limit != 0) {
            FUN_1009a1d0(dst->data + n,
                          dst->data + n + limit,
                          rest - limit);

            int newLen = dst->length - limit;
            if (FUN_1000229a(newLen, 0))
                FUN_10004020(newLen);
        }

        FUN_10002c17();
        return;
    }

    // Compartilhamento por refcount quando a origem inteira é copiada
    if (n != 0 && n == srcLen) {
        char *srcData = src->data ? src->data : (char *)&DAT_10100444;

        if ((unsigned char)srcData[-1] < 0xFE) {
            FUN_10001fd0(1);

            char *p = src->data ? src->data : (char *)&DAT_10100444;
            dst->data = p;
            dst->length = src->length;
            dst->field_0C = src->field_0C;

            p[-1]++; // incremento de refcount
            return;
        }
    }

    // Alocação/preparação e cópia física
    if (FUN_1000229a(n, 1)) {
        char *srcData = src->data ? src->data : (char *)&DAT_10100444;
        char *dstData = dst->data; // preenchido por FUN_1000229a (inferência)

        uint words = n >> 2;
        uint bytes = n & 3;

        uint *dwSrc = (uint *)srcData;
        uint *dwDst = (uint *)dstData;
        for (; words != 0; words--)
            *dwDst++ = *dwSrc++;

        char *bSrc = (char *)dwSrc;
        char *bDst = (char *)dwDst;
        for (; bytes != 0; bytes--)
            *bDst++ = *bSrc++;

        dst->length = n;
        dst->data[n] = '\0';
    }
}
```