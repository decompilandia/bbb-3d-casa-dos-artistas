# Relatório de tradução — `FUN_100af6cb`

## Nome provável (inferência)
`BuscarQuadroOuPosicionar` / rotina de busca binária em tabela ordenada com cache de intervalo e E/S auxiliar.  
A função parece localizar um índice em um array ordenado (`+0x14`) a partir de um valor derivado de `param_2`, usando um cache/intervalo em `+0x20`, e então validar/ajustar o estado de `param_2` via `FUN_100af37b`.

## Assinatura
```c
uint FUN_100af6cb(int param_1, undefined4 param_2)
```

- `param_1`: ponteiro para estrutura/objeto (inferência).
- `param_2`: contexto de fluxo/arquivo/buffer usado pelas funções auxiliares (inferência).
- Retorno: `uint`, normalmente um índice; `0xffffffff` (`-1`) indica falha (inferência).

## Estrutura inferida em `param_1`

| Offset | Tipo inferido | Uso |
|---|---:|---|
| `+0x08` | `int` | total/tamanho base usado para calcular intervalo (`local_8`) |
| `+0x14` | `uint *` | array de chaves ordenadas, indexado por `(uVar6 + uVar7)` |
| `+0x1c` | `signed char *` | tabela de mapeamento/quadros, indexada por `uVar7` ou `uVar4 - 1` |
| `+0x20` | `uint *` | tabela de cache/intervalos, indexada por `iVar3` |
| `+0x24` | `int` | índice/parâmetro passado para `FUN_100af2e7` na primeira consulta |
| `+0x28` | `int` | valor inicial de busca/posicionamento; também usado como limite decrescente |

## Passo a passo

1. Guarda o ponteiro original em `iVar2`.
2. Lê `iVar5 = obj->field28`.
3. Consulta `iVar3 = FUN_100af2e7(param_2, obj->field24)`.
4. Se a consulta falhar (`iVar3 < 0`):
   - define intervalo inicial `uVar7 = 0`, `local_8 = obj->field08`.
5. Se a consulta for bem-sucedida:
   - obtém `uVar4 = obj->field20[iVar3]`.
   - Se `uVar4` não tiver bit 31 setado:
     - chama `FUN_100af37b(param_2, (signed char)obj->field1c[uVar4 - 1])`.
     - retorna `uVar4 - 1` imediatamente.
   - Caso contrário, decodifica cache:
     - `uVar7 = (uVar4 >> 15) & 0x7fff`
     - `local_8 = obj->field08 - (uVar4 & 0x7fff)`
6. Consulta `iVar3 = FUN_100af2e7(param_2, iVar5)`, onde `iVar5` era `field28`.
7. Sobrescreve localmente `param_1 = iVar5` (o ponteiro original permanece em `iVar2`).
8. Se essa consulta falhar:
   - decrementa `param_1` até encontrar leitura válida ou até `param_1 < 2`;
   - se nenhuma leitura for válida, retorna `0xffffffff`.
9. Transforma o valor lido: `uVar4 = FUN_100af7d0(iVar3)`.
10. Calcula o tamanho do intervalo: `iVar5 = local_8 - uVar7`.
11. Se o intervalo tiver mais de 1 elemento, executa busca binária em `obj->field14`:
    - `uVar6 = (local_8 - uVar7) >> 1`
    - compara `uVar4 < obj->field14[uVar6 + uVar7]`
    - ajusta `local_8` e `uVar7` para manter o intervalo correto
    - repete até o intervalo ter tamanho 1.
12. Obtém `iVar5 = (signed char)obj->field1c[uVar7]`.
13. Se `param_1 < iVar5`:
    - chama `FUN_100af37b(param_2, param_1)`
    - retorna `0xffffffff`.
14. Caso contrário:
    - chama `FUN_100af37b(param_2, iVar5)`
    - retorna `uVar7`.

## Chamadas importantes

- `FUN_100af2e7(param_2, int)`: função auxiliar de consulta/leitura (inferência); retorno negativo indica erro.
- `FUN_100af37b(param_2, int)`: função auxiliar de escrita/posicionamento (inferência).
- `FUN_100af7d0(int)`: transformação/decodificação do valor lido (inferência).

## Observações

- A função sobrescreve `param_1` localmente com `iVar5`; o ponteiro original da estrutura é preservado em `iVar2`.
- O array em `+0x14` é tratado como ordenado para busca binária (inferência).
- O cache em `+0x20` pode codificar intervalo inicial quando o bit 31 está setado (inferência).
- `0xffffffff` é usado como valor de falha (inferência).

## Pseudocódigo limpo

```c
uint FUN_100af6cb(Obj *obj, Stream *stream)
{
    Obj *orig = obj;
    int searchStart = obj->field28;

    int r = read_or_query(stream, obj->field24);

    uint low = 0;
    uint high;

    if (r < 0) {
        high = obj->total;
    } else {
        uint cached = obj->cache[r];

        if ((cached & 0x80000000) == 0) {
            write_or_seek(stream, (signed char)obj->frameMap[cached - 1]);
            return cached - 1;
        }

        low = (cached >> 15) & 0x7fff;
        high = obj->total - (cached & 0x7fff);
    }

    r = read_or_query(stream, searchStart);
    int pos = searchStart;

    if (r < 0) {
        do {
            if (pos < 2) break;
            pos--;
            r = read_or_query(stream, pos);
        } while (r < 0);

        if (r < 0) {
            return 0xffffffff;
        }
    }

    uint key = transform(r);
    int len = high - low;

    if (len > 1) {
        do {
            uint midOffset = len >> 1;
            uint less = (key < orig->sortedKeys[midOffset + low]) ? 1 : 0;

            high = high - ((-less) & midOffset);
            low = low + ((less - 1) & midOffset);

            len = high - low;
        } while (len > 1);
    }

    int mapped = (signed char)orig->frameMap[low];

    if (pos < mapped) {
        write_or_seek(stream, pos);
        return 0xffffffff;
    }

    write_or_seek(stream, mapped);
    return low;
}
```