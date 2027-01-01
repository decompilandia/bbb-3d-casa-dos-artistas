# Relatório de Análise — `FUN_1008cdd7`

## 1. Identificação

| Campo | Valor |
|---|---|
| Endereço | `0x1008CDD7` |
| Nome atual (Ghidra) | `FUN_1008cdd7` |
| Nome provável | `ObterOffsetPorIndice` / `TabelaDespacho_Index` / `GetRecordOffsetById` **(inferência)** |
| Tipo | Função **folha** (não chama nenhuma outra função) |
| Efeitos colaterais | Nenhum — função pura, sem escrita em memória |
| Convenção | Parâmetro provavelmente na pilha (`undefined1` ⇒ inteiro de 1 byte lido como `char`/enum) |

**Natureza:** é uma **função de despacho/lookup puro** — converte um índice numérico (0–15) em uma **constante fixa** (offset/ponteiro). Não há loop, não há acesso a memória, não há chamada externa.

---

## 2. Parâmetros

| Parâmetro | Tipo Ghidra | Significado provável |
|---|---|---|
| `param_1` | `undefined1` (byte) | Índice/chave de seleção. Apenas os valores **1–15** possuem entrada própria; **0** e **16–255** caem no caso padrão. |

> Observação: por ser declarado como 1 byte, o domínio real é 0–255, mas semanticamente só 0–15 fazem sentido **(inferência)**.

---

## 3. Tabela de mapeamento (índice → constante retornada)

### 3.1 Na ordem dos índices

| Índice | Valor retornado |
|---:|---|
| `0` | `0x20AB` *(cai no `default`)* |
| 1 | `0x20DD` |
| 2 | `0x210F` |
| 3 | `0x2151` |
| 4 | `0x2185` |
| 5 | `0x21CB` |
| 6 | `0x2213` |
| 7 | `0x2235` |
| 8 | `0x1ED7` |
| 9 | `0x1F05` |
| 10 | `0x1F31` |
| 11 (`0xB`) | `0x1F6E` |
| 12 (`0xC`) | `0x1FAB` |
| 13 (`0xD`) | `0x1FE9` |
| 14 (`0xE`) | `0x2028` |
| 15 (`0xF`) | `0x2058` |
| ≥16 / inválido | `0x20AB` *(default)* |

### 3.2 Na ordem dos endereços (layout físico dos dados)

Reordenando por valor, obtém-se a **ordem física** em que os 16 registros estariam gravados:

| Offset | Índice correspondente | Distância até o próximo |
|---|---|---:|
| `0x1ED7` | 8 | `0x2E` (46) |
| `0x1F05` | 9 | `0x2C` (44) |
| `0x1F31` | 10 | `0x3D` (61) |
| `0x1F6E` | 11 | `0x3D` (61) |
| `0x1FAB` | 12 | `0x3E` (62) |
| `0x1FE9` | 13 | `0x3F` (63) |
| `0x2028` | 14 | `0x30` (48) |
| `0x2058` | 15 | `0x53` (83) |
| `0x20AB` | **default / 0** | `0x32` (50) |
| `0x20DD` | 1 | `0x32` (50) |
| `0x210F` | 2 | `0x42` (66) |
| `0x2151` | 3 | `0x34` (52) |
| `0x2185` | 4 | `0x46` (70) |
| `0x21CB` | 5 | `0x48` (72) |
| `0x2213` | 6 | `0x22` (34) |
| `0x2235` | 7 | *(fim — tamanho desconhecido)* |

**Fatos extraídos desta tabela:**

1. **Os 16 valores são distintos e cobrem um intervalo contíguo** de `0x1ED7` a `0x2235` (862 bytes / `0x35E`), com média de ~54 bytes por registro.
2. **Os espaçamentos são irregulares** (34 a 83 bytes) ⇒ os registros têm **tamanho variável**. Isso é típico de **strings terminadas em NUL** ou de blocos de dados de comprimento variável **(inferência forte)**.
3. **A ordem lógica ≠ ordem física.** Os índices 8–15 apontam para o miolo/bloco inicial, e os índices 1–7 para o bloco final. Ou seja, a tabela foi **embutida fora de ordem** — o que indica que a ordem original dos casos no código-fonte não corresponde à ordem de gravação dos dados.
4. **A entrada `default` (`0x20AB`) está fisicamente no meio da tabela**, entre os índices 15 e 1. Isso é consistente com uma **entrada sentinela/"desconhecido"** gravada no meio do conjunto **(inferência)**.
5. **Não existe `case 0` explícito.** O índice 0 compartilha o retorno do `default`. Pode ser: (a) o índice 0 é reservado para "nenhum/inválido", ou (b) o Ghidra fundiu `case 0` ao `default` na descompilação. Em ambos os casos o comportamento observável é idêntico.

---

## 4. Passo a passo da execução

1. A função lê `param_1` (byte na pilha/registrador).
2. Compara o valor contra a faixa `1..15` (`cmp` + `ja`/`jb` na assembly original — o Ghidra reconstruiu isso como `switch`).
3. Se o valor estiver **fora** de `1..15` (ou seja, for `0` ou `≥16`), retorna a constante sentinela **`0x20AB`**.
4. Caso contrário, seleciona uma das 15 constantes fixas embutidas no corpo da função (provavelmente carregada de uma *jump table*/`.rodata` de constantes, ou montada com uma sequência de `mov eax, imm32`).
5. Retorna a constante em `EAX`. **Nenhuma memória é lida ou escrita; nenhuma função é chamada.**

---

## 5. Globais, estruturas e offsets

- **Variáveis globais acessadas:** nenhuma.
- **Estruturas manipuladas:** nenhuma diretamente.
- **Offsets retornados:** `0x1ED7`, `0x1F05`, `0x1F31`, `0x1F6E`, `0x1FAB`, `0x1FE9`, `0x2028`, `0x2058`, `0x20AB`, `0x20DD`, `0x210F`, `0x2151`, `0x2185`, `0x21CB`, `0x2213`, `0x2235`.

> **Importante sobre a base desses offsets:** os valores retornados (faixa `0x1ED7`–`0x2235`) **não são endereços absolutos válidos** neste módulo — o código da função está em `0x1008xxxx`, o que implica *image base* por volta de `0x10000000`. Portanto esses números só fazem sentido como:
> - **offsets relativos** a uma base carregada em runtime (ponteiro de blob/asset retornado ao chamador, que somará a base), **ou**
> - **RVAs/índices** dentro de uma seção de dados, **ou**
> - **deslocamentos dentro de um arquivo** `.dat`/script carregado pelo jogo.
>
> **(inferência)** — não é possível determinar a base apenas com o corpo desta função; é necessário inspecionar os **chamadores** (quem consome o retorno e como o soma a um ponteiro).

---

## 6. Chamadas importantes

**Nenhuma.** A função é uma folha: não há `call`, não há leitura de globais, não há validação de ponteiros. Todo o trabalho é seleção de constante.

Isso significa que **o valor de retorno só é útil na mão de quem o consome** — o significado real (string, handler, registro de asset) está todo no lado do chamador.

---

## 7. Hipóteses sobre o propósito **(todas inferências)**

1. **Tabela de nomes/strings (mais provável):** dado um ID de recurso (som, animação, sprite, mensagem, tipo de objeto), retorna o offset do nome correspondente num blob de strings. Os tamanhos variáveis (34–83 bytes) reforçam essa leitura.
2. **Tabela de despacho desmembrada:** o original poderia ser um `switch`/`goto` calculado com *handlers*; o decompilador teria capturado apenas os alvos como valores de retorno. Menos provável, pois os alvos estariam na faixa de código `0x1008xxxx`, não em `0x1Exx`.
3. **Índice de asset em arquivo empacotado:** o valor seria um deslocamento de arquivo somado à base do buffer carregado em memória.

Em qualquer das hipóteses, o padrão de uso esperado é:

```c
p = base_blob + FUN_1008cdd7(id);   // (inferência)
```

---

## 8. Pseudocódigo limpo

```c
/*
 * FUN_1008cdd7
 * -----------------------------------------------------------------------
 * Função pura e folha: converte um índice (0..15) em um offset constante.
 * Não acessa globais, não faz chamadas, não tem efeitos colaterais.
 *
 * Os 16 valores retornados são distintos e ocupam a faixa contínua
 * 0x1ED7..0x2235 (862 bytes), com espaçamentos irregulares (34..83 bytes)
 * => registros de tamanho variável, provavelmente strings NUL-terminated
 *    ou blocos de dados de comprimento variável. (inferência)
 *
 * A ordem física dos registros NÃO coincide com a ordem dos índices:
 *   índices 8..15 -> bloco inicial (0x1ED7..0x2058)
 *   índice 0/default -> entrada sentinela no meio (0x20AB)
 *   índices 1..7  -> bloco final (0x20DD..0x2235)
 * -----------------------------------------------------------------------
 */

#define IDX_INVALIDO   0x20AB   /* também retornado para id == 0 */

undefined4 FUN_1008cdd7(undefined1 id)
{
    switch (id) {
        case 0x01: return 0x20DD;
        case 0x02: return 0x210F;
        case 0x03: return 0x2151;
        case 0x04: return 0x2185;
        case 0x05: return 0x21CB;
        case 0x06: return 0x2213;
        case 0x07: return 0x2235;

        case 0x08: return 0x1ED7;
        case 0x09: return 0x1F05;
        case 0x0A: return 0x1F31;
        case 0x0B: return 0x1F6E;
        case 0x0C: return 0x1FAB;
        case 0x0D: return 0x1FE9;
        case 0x0E: return 0x2028;
        case 0x0F: return 0x2058;

        default:   /* id == 0 ou id >= 16 */
            return IDX_INVALIDO;
    }
}
```

### Versão equivalente como tabela (mais legível)

```c
/* Tabela na ordem física dos registros (offsets crescentes).
   O índice lógico é armazenado ao lado. (inferência) */
static const struct {
    undefined4 offset;   /* deslocamento no blob de dados */
    undefined1 indice;   /* índice lógico correspondente  */
} g_tabela_1008cdd7[16] = {
    { 0x1ED7, 8  },
    { 0x1F05, 9  },
    { 0x1F31, 10 },
    { 0x1F6E, 11 },
    { 0x1FAB, 12 },
    { 0x1FE9, 13 },
    { 0x2028, 14 },
    { 0x2058, 15 },
    { 0x20AB, 0  },   /* sentinela / "desconhecido" */
    { 0x20DD, 1  },
    { 0x210F, 2  },
    { 0x2151, 3  },
    { 0x2185, 4  },
    { 0x21CB, 5  },
    { 0x2213, 6  },
    { 0x2235, 7  },
};

undefined4 FUN_1008cdd7_tabela(undefined1 id)
{
    undefined1 i;

    if (id == 0 || id > 15)
        return 0x20AB;              /* entrada sentinela */

    for (i = 0; i < 16; i++)
        if (g_tabela_1008cdd7[i].indice == id)
            return g_tabela_1008cdd7[i].offset;

    return 0x20AB;                  /* inalcançável */
}
```

---

## 9. Recomendações para a análise seguinte

1. **XREF para os chamadores** de `FUN_1008cdd7` — é a única forma de descobrir a base à qual os offsets `0x1ED7..0x2235` devem ser somados.
2. **Definir nesses offsets como dados** (`D`) no Ghidra e verificar se aparecem strings ASCII/UTF-8 imprimíveis — confirmaria (ou descartaria) a hipótese de tabela de nomes.
3. **Renomear** a função para algo como `ObterOffsetRegistroPorIndice` após confirmar o uso.
4. Verificar se existe uma **função irmã** que faz o caminho inverso (offset → índice), o que caracterizaria uma tabela de busca bidirecional.