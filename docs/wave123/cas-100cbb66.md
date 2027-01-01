# Relatório de tradução — `FUN_100cbb66`

## Nome provável
`FUN_100cbb66` — rotina de enumeração/cópia de itens para uma tabela global (inferência).  
Não há nome simbólico disponível no decompilado; o nome provável descreve o comportamento observado.

## Assinatura
```c
void FUN_100cbb66(void);
```

- **Parâmetros:** nenhum.
- **Retorno:** `void`.

## Globais / estruturas envolvidas

| Símbodo | Tipo observado | Uso |
|---|---|---|
| `PTR_DAT_1011b8c4` | ponteiro para estrutura global | base da tabela/estado manipulado |
| `DAT_10100374` | ponteiro de função | chamada sem argumentos; retorna quantidade |
| `DAT_10100370` | ponteiro de função | chamada por item com índice, buffer e tamanho `0x30` |

### Offsets observados em `PTR_DAT_1011b8c4`

| Offset | Tipo | Significado inferido |
|---|---|---|
| `+0xafc` | `int` | quantidade de itens retornada por `DAT_10100374`, limitada a `0x20` (32) |
| `+0xb00` | base de array | início da tabela de itens |
| stride `0x51` (81 bytes) | por item | avanço entre entradas da tabela |

### Variáveis locais

| Nome | Tipo | Observação |
|---|---|---|
| `local_34` | `undefined1[8]` | buffer local usado como destino da chamada `DAT_10100370` |
| `local_2c` | `undefined1[40]` | buffer local usado como origem da chamada `FUN_100d1c5b` |

> Observação: a chamada `DAT_10100370(..., local_34, 0x30)` usa tamanho `0x30` (48), maior que `local_34[8]` isoladamente; isso sugere que `local_34` e `local_2c` formam uma área contígua de 48 bytes no stack (inferência).

## Passo a passo

1. Chama a função apontada por `DAT_10100374` sem argumentos.
2. Armazena o valor retornado em `PTR_DAT_1011b8c4 + 0xafc`.
3. Se esse valor for maior que `0x1f` (31), limita para `0x20` (32).
4. Inicializa:
   - `iVar3 = 0` — offset acumulado na tabela global;
   - `iVar2 = 0` — índice do item.
5. Se a quantidade em `+0xafc` for maior que zero, entra no laço.
6. Para cada item:
   - chama `DAT_10100370(iVar2, local_34, 0x30)`;
   - chama `FUN_100d1c5b(PTR_DAT_1011b8c4 + iVar3 + 0xb00, local_2c, 0x50)`;
   - incrementa `iVar2` em 1;
   - incrementa `iVar3` em `0x51` (81).
7. Repete enquanto `iVar2 < quantidade`.
8. Retorna.

## Chamadas importantes

| Chamada | Papel inferido |
|---|---|
| `(*DAT_10100374)()` | obtém a quantidade de itens a processar |
| `(*DAT_10100370)(iVar2, local_34, 0x30)` | obtém/preenche dados do item de índice `iVar2` em buffer local |
| `FUN_100d1c5b(dest, local_2c, 0x50)` | copia/processa 80 bytes (`0x50`) do buffer local para a entrada da tabela global |

> `FUN_100d1c5b` não teve seu corpo analisado aqui; seu papel exato (cópia, serialização, conversão) é inferência.

## Pseudocódigo limpo

```c
void FUN_100cbb66(void)
{
    int count;
    int index = 0;
    int offset = 0;
    unsigned char localBuffer[48]; // local_34 + local_2c, inferência

    count = DAT_10100374();
    global->count = count;

    if (global->count > 0x1F) {
        global->count = 0x20;
    }

    if (global->count > 0) {
        do {
            DAT_10100370(index, localBuffer, 0x30);

            FUN_100d1c5b(
                (unsigned char *)global + offset + 0xB00,
                localBuffer + 8, // local_2c, inferência de layout
                0x50
            );

            index++;
            offset += 0x51;
        } while (index < global->count);
    }
}
```

> O acesso `localBuffer + 8` é uma inferência baseada na declaração separada de `local_34[8]` e `local_2c[40]`. O decompilado original passa `local_2c` diretamente.