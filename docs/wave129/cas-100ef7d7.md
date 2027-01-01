# Relatório de Análise — `FUN_100ef7d7`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x100EF7D7` |
| Nome atual (Ghidra) | `FUN_100ef7d7` |
| Nome provável | `Objeto_Init` / `Objeto_Criar` (construtor com alocação) **(inferência)** |
| Convenção | 2 argumentos; `param_1` tem papel de `this` (ponteiro do objeto) **(inferência)** |
| Retorno | `0` = sucesso, `-1` (`0xFFFFFFFF`) = ponteiro nulo |
| Tamanho do objeto gerenciado | `0x168` = **360 bytes** |

**Justificativa do nome:** a função não retorna o ponteiro alocado — ela *recebe* o ponteiro pronto, zera a memória, preenche campos e aloca três buffers internos. Esse padrão (validação de `this` + `memset` + alocações + código de erro) é típico de **construtor/`Init`** de um tipo opaco em C, não de uma função "factory".

---

## 2. Parâmetros

| Parâmetro | Tipo | Papel | Observação |
|---|---|---|---|
| `param_1` | `undefined4 *` | Ponteiro para a estrutura de `0x168` bytes que será inicializada | Única validação feita: comparação com `NULL` |
| `param_2` | `undefined4` | Valor arbitrário (ID / handle / dono / índice) gravado em `+0x150` | **Não é validado nem convertido** |

---

## 3. Resumo do comportamento

1. Rejeita ponteiro nulo retornando `-1`.
2. Zera integralmente os 360 bytes da estrutura.
3. Grava um campo de capacidade/tamanho (`0x1100`) em `+0x04`.
4. Aloca **três** buffers via `FUN_100d244c`, todos etiquetados com a mesma constante de string e linhas de origem consecutivas (`0xAB`, `0xAE`, `0xAF`).
5. Grava `param_2` em `+0x150`.
6. Retorna `0`.

Não há liberação de memória, nem rollback em caso de falha de alocação.

---

## 4. Passo a passo

| # | Operação | Offset / Valor | Comentário |
|---|---|---|---|
| 1 | `if (param_1 == NULL) return -1;` | — | Guarda de ponteiro nulo |
| 2 | `_memset(param_1, 0, 0x168)` | `0x000–0x167` | Zera a estrutura inteira; campos não tocados abaixo ficam em zero |
| 3 | `param_1[1] = 0x1100` | `+0x04` | `0x1100` = **4352** — coincide exatamente com o tamanho do 1º buffer **(inferência: campo de capacidade)** |
| 4 | `FUN_100d244c(0, 0x1100, STR, 0xAB)` | — | Aloca 4352 bytes |
| 5 | `*param_1 = resultado` | `+0x00` | Ponteiro do buffer A |
| 6 | `param_1[6] = 0x40` | `+0x18` | `0x40` = **64** — definido **antes** de ser usado no cálculo do 3º tamanho |
| 7 | `FUN_100d244c(0, 0x80, STR, 0xAE)` | — | Aloca 128 bytes |
| 8 | `param_1[4] = resultado` | `+0x10` | Ponteiro do buffer B |
| 9 | `FUN_100d244c(0, param_1[6] << 2, STR, 0xAF)` | `0x40 << 2` = **256** | O `<< 2` indica **elemento de 4 bytes** (ponteiro ou `dword`) **(inferência)** |
| 10 | `param_1[5] = resultado` | `+0x14` | Ponteiro do buffer C (array de 64 elementos de 4 bytes) |
| 11 | `param_1[0x54] = param_2` | `+0x150` | Armazena o segundo argumento |
| 12 | `return 0` | — | Sucesso |

---

## 5. Layout da estrutura (inferido)

Base: `param_1`. Todos os offsets são **inferidos** a partir dos índices do descompilado.

| Offset | Índice | Conteúdo | Tamanho | Status |
|---|---|---|---|---|
| `0x00` | `[0x00]` | Ponteiro → buffer A | 4352 B (`0x1100`) | Inicializado |
| `0x04` | `[0x01]` | Capacidade/tamanho de A | dword = `0x1100` | Inicializado |
| `0x08` | `[0x02]` | — | — | Zero (não tocado) |
| `0x0C` | `[0x03]` | — | — | Zero (não tocado) |
| `0x10` | `[0x04]` | Ponteiro → buffer B | 128 B (`0x80`) | Inicializado |
| `0x14` | `[0x05]` | Ponteiro → buffer C | 256 B (`0x100`) | Inicializado |
| `0x18` | `[0x06]` | Contagem de elementos de C | dword = `0x40` (64) | Inicializado |
| `0x1C–0x14F` | — | Desconhecido | — | Zero (não tocado) |
| `0x150` | `[0x54]` | Cópia de `param_2` | dword | Inicializado |
| `0x154–0x167` | — | Desconhecido | 20 B | Zero (não tocado) |

**Observações de layout:**
- O buffer B (128 B) **não tem campo de tamanho correspondente** gravado nesta função — o tamanho pode estar implícito no código, ou ser gravado por outra função **(incerteza)**.
- Há um "buraco" de 20 bytes no fim (`0x154–0x167`) que nunca é escrito aqui; pode ser usado por outro método ou conter padding/terminador.
- A estrutura tem no mínimo `0x55` dwords (341) de extensão útil, arredondada para 360.

---

## 6. Globais e constantes referenciadas

| Símbolo | Tipo | Uso |
|---|---|---|
| `s_F__dev_fmodsrc372win_ogg_vorbis__1012386c` | `char *` (constante) | Passada como 3º argumento nas **três** alocações |

**Sobre a constante (⚠ ponto de atenção):** o rótulo do Ghidra decodifica para um caminho de arquivo-fonte no estilo `F:\dev\fmodsrc\372\win\ogg_vorbis\...`. Isso é **atípico** para um binário Blitz3D/BBB3D e sugere duas possibilidades:
- **(a)** o binário estática-linka uma biblioteca de áudio/terceiros cujas unidades foram compiladas com esse caminho de build; ou
- **(b)** o rótulo é enganoso e a string é, na verdade, uma *tag* de módulo/nome de subsistema usada pelo rastreador de memória.

Não é possível decidir apenas com este trecho — **marcado como incerto**.

Os números `0xAB` (171), `0xAE` (174) e `0xAF` (175) são quase certamente **números de linha de origem**, o que faz sentido: as três alocações estariam no mesmo arquivo, separadas por poucas linhas — consistente com um único corpo de construtor. **(inferência)**

---

## 7. Chamadas importantes

### `FUN_100d244c(0, tamanho, arquivo, linha)` → `void *`
Wrapper de **alocação com rastreamento de depuração** **(inferência)**.

| Arg | Valor | Interpretação |
|---|---|---|
| 1º | `0` | Identificador de heap/pool, tipo ou flags — sempre `0` nas três chamadas |
| 2º | `0x1100` / `0x80` / `0x100` | Tamanho em bytes |
| 3º | `s_F__dev_...` | Arquivo-fonte (tag de depuração) |
| 4º | `0xAB` / `0xAE` / `0xAF` | Linha de origem |

**Ressalvas:**
- A função **não verifica** se o retorno é `NULL`. Ou o alocador nunca falha (aborta internamente), ou há um risco real de ponteiro nulo no objeto. **(inferência)**
- Não há contraparte de `free` nesta função; o destrutor correspondente deve liberar `+0x00`, `+0x10` e `+0x14`.

### `_memset(param_1, 0, 0x168)`
Zera a estrutura. Importa porque garante que os campos em `0x08`, `0x0C`, `0x1C–0x14F` e `0x154–0x167` fiquem deterministicamente em zero.

---

## 8. Tratamento de erro

- **Único caminho de falha:** `param_1 == NULL` → retorna `-1`.
- **Ausente:** verificação de falha nas três alocações; **ausente:** rollback (nenhum `free` parcial se a 2ª ou 3ª alocação falhasse).
- Isso reforça a leitura de que `FUN_100d244c` é um alocador "que nunca falha" ou que aborta. **(inferência)**

---

## 9. Pseudocódigo limpo

```c
/*
 * Inicializa uma estrutura de 0x168 (360) bytes.
 *   this    -> [in]  ponteiro do objeto (deve ser válido)
 *   valor2  -> [in]  valor arbitrário gravado em +0x150
 * Retorna 0 em sucesso, -1 se 'this' for nulo.
 */
int Objeto_Init(Objeto *this, int valor2)
{
    void *bufA, *bufB, *bufC;

    if (this == NULL)
        return -1;

    /* Zera todo o objeto: campos não preenchidos abaixo ficam em 0 */
    memset(this, 0, 0x168);

    /* --- Buffer A: 4352 bytes --- */
    this->capacidade_A = 0x1100;                                  /* +0x04 */
    bufA = AlocarDbg(0, 0x1100, ARQ_ORIGEM, 0x0AB);               /* linha 171 */
    this->buf_A = bufA;                                           /* +0x00 */

    /* --- Buffer B: 128 bytes --- */
    bufB = AlocarDbg(0, 0x080, ARQ_ORIGEM, 0x0AE);                /* linha 174 */
    this->buf_B = bufB;                                           /* +0x10 */

    /* --- Buffer C: 64 elementos de 4 bytes = 256 bytes --- */
    this->contagem_C = 0x40;                                      /* +0x18 */
    bufC = AlocarDbg(0, this->contagem_C * 4, ARQ_ORIGEM, 0x0AF); /* linha 175 */
    this->buf_C = bufC;                                           /* +0x14 */

    /* --- Guarda o argumento de entrada --- */
    this->valor2 = valor2;                                        /* +0x150 */

    return 0;
}
```

Versão fiel ao descompilado (sem renomear campos):

```c
int FUN_100ef7d7(undefined4 *p, undefined4 v2)
{
    if (p == 0)
        return -1;

    memset(p, 0, 0x168);

    p[0x01] = 0x1100;
    p[0x00] = FUN_100d244c(0, 0x1100, STR, 0xAB);

    p[0x06] = 0x40;
    p[0x04] = FUN_100d244c(0, 0x080, STR, 0xAE);
    p[0x05] = FUN_100d244c(0, p[0x06] << 2, STR, 0xAF);

    p[0x54] = v2;
    return 0;
}
```

---

## 10. Pontos em aberto / sugestões de investigação

1. **Semântica real dos buffers** — 4352 B, 128 B e um array de 64 slots de 4 B não bastam para identificar o tipo. Vale examinar quem **lê** `+0x00`, `+0x10` e `+0x14` em outras funções.
2. **Destrutor** — procurar uma função que faça `free(p[0x00])`, `free(p[0x04])`, `free(p[0x05])` para confirmar o layout e o tamanho real do objeto.
3. **`param_2` em `+0x150`** — rastrear leituras desse offset para descobrir se é ID de entidade, handle, canal ou dono.
4. **`FUN_100d244c`** — confirmar a assinatura (o primeiro argumento `0` é heap? tipo? flags?) e se ela aborta em falta de memória.
5. **A constante de string** — verificar o conteúdo literal em `0x1012386C`-aprox para resolver a dúvida entre "caminho de arquivo FMOD" e "tag de módulo".
6. **Ausência de checagem de `NULL`** nas alocações — se o alocador puder retornar nulo, há bug latente de NULL-deref em uso posterior.