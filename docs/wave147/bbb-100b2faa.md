# Relatório de Análise — `FUN_100b2faa`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x100B2FAA` |
| Nome atual (Ghidra) | `FUN_100b2faa` |
| Nome provável | `ExpandirIndicesParaTabela32` / `ConverterIndicesEmRegistros` (inferência) |
| Tipo | Função folha (sem chamadas externas), loop puro em linha |
| Natureza | Rotina utilitária de **lookup/expansão**: converte um array de índices de 1 byte em registros de 4 bytes usando uma tabela de correspondência |

**Resumo em uma linha:** para cada byte-índice lido da origem, copia 3 bytes da entrada correspondente de uma tabela de stride 4 para um registro de stride 4 no destino, deixando o 4º byte do destino intacto.

---

## 2. Assinatura proposta

```c
void ExpandirIndicesParaTabela32(uint8_t *destino,
                                 const uint8_t *indices,
                                 int contagem,
                                 const uint8_t *tabela);
```

---

## 3. Parâmetros

| Parâmetro | Tipo real (inferido) | Papel | Observações |
|---|---|---|---|
| `param_1` | `uint8_t *` (stride **4 bytes**) | **Destino** — buffer de saída | Avança `+4` bytes por iteração; só escreve nos offsets `+0`, `+1`, `+2` |
| `param_2` | `const uint8_t *` (stride **1 byte**) | **Fonte de índices** — array de bytes 0..255 | Lido em `param_2[i]` |
| `param_3` | `int` (com sinal) | **Contagem** de elementos a converter | Se `<= 0`, a função não faz nada (safe no-op) |
| `param_4` | `const uint8_t *` (stride **4 bytes**) | **Tabela de correspondência** | Indexada como `tabela + idx*4`; presumivelmente 256 entradas × 4 B = 1024 B (inferência) |

---

## 4. Passo a passo

1. `iVar2 = 0` — inicializa o contador/índice de iteração.
2. `if (0 < param_3)` — guarda o `do/while`: se a contagem for zero ou negativa, a função retorna imediatamente sem tocar em memória.
3. **No topo de cada iteração:**
   1. `pbVar1 = (byte *)(param_2 + iVar2)` — calcula o endereço do índice atual.
   2. `*pbVar1` — carrega o byte-índice (valor 0..255, por ser `uint8`).
   3. `*param_1 = tabela[(idx*4) + 0]` — grava o **1º byte** da entrada da tabela no registro de destino.
   4. `iVar2++` — incrementa o contador. *(A posição exata deste incremento é um artefato do descompilador/agendamento de instruções; semanticamente equivale a incrementar uma vez por volta.)*
   5. `param_1[1] = tabela[(idx*4) + 1]` — grava o **2º byte**.
   6. `param_1[2] = tabela[(idx*4) + 2]` — grava o **3º byte**.
   7. `param_1 += 4` — avança o ponteiro de destino para o próximo registro de 4 bytes.
4. Repete enquanto `iVar2 < param_3`.
5. Retorna sem valor.

---

## 5. Mapa de memória / offsets

### Tabela de origem (`param_4`) — stride 4
| Offset | Uso |
|---|---|
| `+0` | Byte lido → escrito em `destino[+0]` |
| `+1` | Byte lido → escrito em `destino[+1]` |
| `+2` | Byte lido → escrito em `destino[+2]` |
| `+3` | **Nunca lido** (padding, canal alfa, ou campo ignorado — inferência) |

Tamanho mínimo exigido: `256 × 4 = 1024` bytes (inferência, derivada do índice ser `uint8`).

### Registro de destino (`param_1`) — stride 4
| Offset | Uso |
|---|---|
| `+0` | Escrito |
| `+1` | Escrito |
| `+2` | Escrito |
| `+3` | **Preservado** — a função não o toca |

### Fonte de índices (`param_2`) — stride 1
| Offset | Uso |
|---|---|
| `+i` | Índice de 1 byte para a i-ésima iteração |

### Globais
Nenhum global é referenciado diretamente: todos os dados chegam por parâmetro. (Não há acesso a `undefined` de segmento estático nesta função.)

---

## 6. Chamadas importantes

**Nenhuma.** A função não chama bibliotecas, não faz `call`, não usa pilha para argumentos nem toca em alocação. É uma rotina pura de conversão de buffer — tipicamente chamada por um conversor de superfície/textura, decodificador de tilemap ou carregador de assets (inferência).

---

## 7. Observações técnicas e de segurança

- **Ausência de verificação de limites:** o índice é lido como `uint8` (0..255), então o acesso máximo é `tabela + 1023`. Isso é seguro **somente se** a tabela tiver ao menos 1024 bytes. Não há validação de `param_4`.
- **Ausência de validação de ponteiros:** nem `param_1` nem `param_2` são checados contra `NULL`.
- **Tratamento de contagem negativa:** correto — o `if (0 < param_3)` evita que um `do/while` execute uma iteração indevida com contagem negativa.
- **Byte 3 do destino não inicializado:** se o chamador não pré-preencher esse byte, ele conterá lixo. Isso sugere que o destino é pré-inicializado (ex.: alfa já definido) ou que o 4º byte tem outro significado (inferência).
- **Sobreposição (aliasing):** não há proteção contra `param_1` e `param_2` se sobreporem; como o destino avança 4 bytes e a fonte 1 byte, um aliasing parcial corromperia a leitura.
- **Padrão típico de Blitz3D:** expansão de textura indexada de 8 bits (paleta) para um buffer de 32 bits, ou expansão de array de índices de vértices/tiles em registros maiores (inferência).

---

## 8. Pseudocódigo limpo

```c
// Converte um array de índices de 1 byte em registros de 4 bytes,
// usando uma tabela de correspondência com stride 4.
//
// destino  : buffer de saída (stride 4 bytes; o byte [+3] é preservado)
// indices  : array de bytes-fonte (stride 1 byte), valores 0..255
// contagem : número de elementos a converter (<= 0 => no-op)
// tabela   : tabela de lookup, entradas de 4 bytes (mín. 1024 bytes)
void ExpandirIndicesParaTabela32(uint8_t *destino,
                                 const uint8_t *indices,
                                 int contagem,
                                 const uint8_t *tabela)
{
    for (int i = 0; i < contagem; i++) {
        uint8_t       idx = indices[i];                    // 0..255
        const uint8_t *src = tabela + (uint32_t)idx * 4;   // entrada de 4 bytes
        uint8_t       *dst = destino + (size_t)i * 4;      // registro de 4 bytes

        dst[0] = src[0];
        dst[1] = src[1];
        dst[2] = src[2];
        /* dst[3] intencionalmente não escrito (inferência: alfa/padding) */
    }
}
```

### Versão equivalente com ponteiros explícitos (mais próxima do assembly)

```c
void ExpandirIndicesParaTabela32(uint8_t *pDst, const uint8_t *pSrc,
                                 int n, const uint8_t *pTab)
{
    if (n <= 0)
        return;

    do {
        uint8_t idx = *pSrc++;              // índice de 1 byte
        uint32_t off = (uint32_t)idx << 2;  // idx * 4

        pDst[0] = pTab[off + 0];
        pDst[1] = pTab[off + 1];
        pDst[2] = pTab[off + 2];

        pDst += 4;                           // stride do destino
    } while (--n > 0);
}
```