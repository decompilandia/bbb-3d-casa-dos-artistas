# Relatório de Análise — `FUN_100b1ddb`

## 1. Identificação

| Item | Valor |
|---|---|
| Nome original (Ghidra) | `FUN_100b1ddb` |
| Nome provável | `AplicarTabelaDeSubstituicao` / `CodificarBufferPorTabela` **(inferência)** |
| Endereço | `0x100B1DDB` |
| Tipo | Função utilitária, sem chamadas externas |
| Assinatura corrigida | `void AplicarTabelaDeSubstituicao(TDescBuffer *desc, uint8_t *buf)` |

> **Observação sobre a tipagem:** o Ghidra declarou `param_1` como `int`, mas a função faz `*(param_1 + 9)` e `*(param_1 + 4)`, ou seja, é um **ponteiro para estrutura**, não um inteiro. O nome `param_1` é enganoso.

---

## 2. Parâmetros

| Parâmetro | Tipo real | Descrição |
|---|---|---|
| `param_1` | `TDescBuffer*` | Ponteiro para um descritor/registro de bloco de dados **(inferência)**. Fornece o tamanho e o "modo". |
| `param_2` | `uint8_t*` | Ponteiro para o buffer de bytes a ser transformado. É **modificado in-place**. |

---

## 3. Estruturas e offsets globais

### 3.1 Estrutura apontada por `param_1`

| Offset | Tamanho | Uso observado | Observação |
|---|---|---|---|
| `+0x00` | — | Não lido nesta função | Provável ponteiro/campo de dados **(inferência)** |
| `+0x04` | `int32` | **Tamanho** do bloco, em bytes | Comparado com sinal (`param_2 < fim`) |
| `+0x08` | — | Não lido | Desconhecido |
| `+0x09` | `uint8` | **Seletor de modo/tabela** | Valores aceitos: `1`, `2`, `4` |

### 3.2 Tabelas globais de substituição

Três tabelas com **256 entradas de 1 byte** cada (distância constante de `0x100` entre elas):

| Símbolo Ghidra | Endereço | Modo que a usa |
|---|---|---|
| `DAT_10117F60` | `0x10117F60` | `1` |
| `DAT_10118060` | `0x10118060` | `2` |
| `DAT_10118160` | `0x10118160` | `4` |

O espaçamento exato de `0x100` bytes confirma que são **três tabelas de 256 entradas consecutivas na mesma região de dados** (alta confiança). Cada tabela mapeia `valor_do_byte → valor_substituído`, o que é a assinatura clássica de uma **cifra de substituição monoalfabética sobre bytes** (não necessariamente uma permutação — pode haver entradas repetidas).

---

## 4. Passo a passo

1. **Lê o seletor de modo**: `modo = *(uint8_t*)(param_1 + 0x09)`.
2. **Validação superior**: se `modo >= 8`, sai imediatamente sem tocar no buffer.
   - O limite `8` sugere que o campo é tratado como um valor de 3 bits ou como uma *flag* de 3 posições **(inferência)**.
3. **Calcula o ponteiro fim**: `fim = param_2 + *(int32_t*)(param_1 + 0x04)`.
4. **Seleciona a tabela** com base no modo:
   - `modo == 1` → `DAT_10117F60`
   - `modo == 2` → `DAT_10118060`
   - `modo == 4` → `DAT_10118160`
   - **qualquer outro valor** (`0`, `3`, `5`, `6`, `7`) → **retorna sem fazer nada** (no-op silencioso).
5. **Aplica a substituição byte a byte**, enquanto `param_2 < fim` (comparação **com sinal**):
   - `*param_2 = tabela[*param_2];`
   - `param_2++;`
6. Retorna.

### Comportamentos notáveis

- **Tamanho ≤ 0 é seguro**: como a comparação é com sinal, um `tamanho` negativo ou zero em `+0x04` faz o laço nunca executar. Não há risco de underflow aqui.
- **Tamanho grande é perigoso**: não há nenhuma verificação contra o tamanho real do buffer. Um descritor corrompido em `+0x04` causa **estouro de buffer** (write overflow).
- **Transformação reversível?** Se cada tabela for uma involução (`T[T[x]] == x`), a mesma função serve para codificar e decodificar. Isso é comum em ofuscação simples, mas **não pode ser confirmado** apenas pelo desmonte — precisaria inspecionar o conteúdo dos 256 bytes em `0x10117F60`. **(inferência)**
- **Modos ausentes**: os modos `0`, `3`, `5`, `6`, `7` são aceitos pela validação (`< 8`) mas descartados pelo `switch`. Isso indica que a validação é apenas um filtro grosseiro e que o conjunto real de modos válidos é `{1, 2, 4}`. **(inferência)**

---

## 5. Chamadas importantes

**Nenhuma.** A função não chama nenhuma rotina externa:

- Não há chamadas a funções de biblioteca, alocação, ou I/O.
- Todo o trabalho é feito por um laço inline de substituição.
- As únicas referências externas são as **três tabelas globais** de dados.

Isso é consistente com uma rotina de baixo nível chamada em laço por um sistema maior (savegame, rede, ou carregamento de assets). **(inferência)**

---

## 6. Contexto de uso (BBB3D / Casa dos Artistas)

Pelo padrão — descritor com tamanho + seletor de codificação + buffer in-place + três tabelas de 256 bytes — o uso mais provável é **ofuscação/codificação de blocos de dados**, por exemplo:

- ofuscação de dados de savegame ou de configuração;
- codificação de payloads antes de envio/recepção em rede;
- decodificação de seções de arquivos de assets.

Nenhum desses usos pode ser confirmado sem ver os chamadores. **(inferência)**

---

## 7. Pseudocódigo limpo

```c
/* --- Estrutura do descritor (reconstruída) --- */
typedef struct {
    /* 0x00 */ /* não usado nesta função */
    /* 0x04 */ int32_t  tamanho;   /* nº de bytes a processar */
    /* 0x08 */ /* não usado nesta função */
    /* 0x09 */ uint8_t  modo;      /* seletor de tabela: 1, 2 ou 4 */
} TDescBuffer;

/* --- Tabelas globais de substituição (256 bytes cada) --- */
extern const uint8_t TABELA_MODO_1[256];  /* 0x10117F60 */
extern const uint8_t TABELA_MODO_2[256];  /* 0x10118060 */
extern const uint8_t TABELA_MODO_4[256];  /* 0x10118160 */

/*
 * Aplica, in-place, uma substituição de bytes sobre o buffer,
 * usando a tabela indicada pelo campo 'modo' do descritor.
 * Modos não reconhecidos resultam em no-op.
 */
void AplicarTabelaDeSubstituicao(TDescBuffer *desc, uint8_t *buf)
{
    uint8_t  modo;
    uint8_t *fim;
    const uint8_t *tabela;

    modo = desc->modo;                 /* [desc + 0x09] */

    if (modo >= 8)                     /* filtro grosseiro de validade */
        return;

    fim = buf + desc->tamanho;         /* [desc + 0x04] */

    switch (modo) {
        case 1: tabela = TABELA_MODO_1; break;
        case 2: tabela = TABELA_MODO_2; break;
        case 4: tabela = TABELA_MODO_4; break;
        default:
            return;                    /* modos 0, 3, 5, 6, 7 -> no-op */
    }

    /* comparação com sinal: tamanho <= 0 => laço não executa */
    while ((intptr_t)buf < (intptr_t)fim) {
        *buf = tabela[*buf];
        buf++;
    }
}
```

---

## 8. Resumo executivo

Rotina curta e autocontida que **substitui byte a byte** o conteúdo de um buffer usando uma das três tabelas de 256 entradas escolhidas por um seletor gravado no offset `+0x09` de um descritor; o extente do processamento vem do campo `int32` em `+0x04`. Modos fora de `{1, 2, 4}` são ignorados silenciosamente. Não há chamadas externas nem validação do tamanho real do buffer — a única salvaguarda é a comparação com sinal, que neutraliza comprimentos zero ou negativos.