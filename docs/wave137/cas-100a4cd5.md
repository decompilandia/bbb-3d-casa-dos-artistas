# Relatório de Análise — `FUN_100a4cd5`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x100A4CD5` |
| Nome atual | `FUN_100a4cd5` |
| Nome provável | `Handle_AccessChecked` / `b3d_HandleDispatch` — *wrapper* de acesso seguro a *handle* de objeto (inferência) |
| Assinatura | `int FUN_100a4cd5(uint handle, uint arg2, uint arg3)` |
| Retorno | resultado da operação interna, ou `-1` em caso de *handle* inválido |
| Convenção | cdecl (padrão Blitz3D/MSVC x86), 3 parâmetros escalares de 32 bits |

**Natureza da função:** é um *dispatcher* fino. Ela **não** faz o trabalho pesado: valida um índice/*handle* contra uma tabela global de entradas, e se válido encaminha tudo para `FUN_100a4d3a`, envolvendo a chamada com um par de funções de pré/pós-processamento (`FUN_100a8bbb` / `FUN_100a8c1a`).

---

## 2. Globais e estruturas envolvidas

### 2.1 Variáveis globais

| Símbolo | Papel provável | Evidência |
|---|---|---|
| `DAT_1016a5a0` | Contador/capacidade total de entradas já alocadas na tabela (limite superior do *handle*) | Usado como limite exclusivo na comparação `param_1 < DAT_1016a5a0` |
| `DAT_1016a4a0` | Array de **ponteiros para blocos** de entradas (cada ponteiro ocupa 4 bytes) | Indexado por `param_1 >> 5` |

### 2.2 Layout da tabela (derivado da aritmética de ponteiros)

A expressão `(&DAT_1016a4a0)[param_1 >> 5] + 4 + (param_1 & 0x1f) * 0x24` revela:

- **Tamanho da entrada:** `0x24` = **36 bytes**
- **Entradas por bloco:** `0x20` = **32** (máscara `0x1f`, deslocamento `>> 5`)
- **Tamanho do bloco:** 32 × 36 = `0x2D0` = **720 bytes**
- **Offset do byte de flags dentro da entrada:** `+4`

```c
typedef struct {
    /* 0x00 */ uint   campo0;      // não lido nesta função (desconhecido)
    /* 0x04 */ byte   flags;       // bit0 = entrada ativa/válida/alocada
    /* 0x05 */ byte   resto[0x1F]; // restante dos 36 bytes
} TEntrada;                        // sizeof == 0x24
```

> **Nota:** o byte de flags está em `+4`, e não em `+0`. Isso indica que os 4 primeiros bytes da entrada guardam algo (tipo, ID, ponteiro ou contador) que **não** é consultado aqui — a validação usa apenas o bit 0 do byte em `+4`.

---

## 3. Passo a passo

1. **Verificação de limites** — compara `param_1` (o *handle*/índice) com `DAT_1016a5a0`. Se `param_1 >= DAT_1016a5a0`, o índice está fora da faixa e o fluxo salta direto para o tratamento de erro (passo 7).

2. **Cálculo do endereço da entrada** — divide o *handle* em índice de bloco (`param_1 >> 5`) e índice dentro do bloco (`param_1 & 0x1f`), obtém o ponteiro do bloco em `DAT_1016a4a0[bloco]` e soma `4 + (índice_local * 0x24)` para chegar ao byte de flags.

3. **Teste de validade** — faz `AND` com `1`. Se o bit 0 estiver **limpo**, a entrada existe mas não está marcada como ativa/válida → cai no tratamento de erro (passo 7).

4. **Pré-operação** — chama `FUN_100a8bbb(param_1)`. Recebe apenas o *handle*; o retorno é descartado. Papéis plausíveis (inferência): *lock* da entrada, incremento de contagem de uso, obtenção do ponteiro do objeto, ou "prepara/valida estado interno".

5. **Operação real** — chama `FUN_100a4d3a(param_1, param_2, param_3)`, repassando os três parâmetros **sem qualquer alteração**. O retorno é guardado em `uVar1`.

6. **Pós-operação** — chama `FUN_100a8c1a(param_1)`, simetricamente a `FUN_100a8bbb` (inferência: *unlock* / liberação / decremento). Em seguida devolve `uVar1`.

7. **Caminho de erro** (índice fora da faixa **ou** bit de validade limpo):
   - `FUN_1009dd1d()` → devolve ponteiro para uma global de **código de erro**; escreve `9`.
   - `FUN_1009dd26()` → devolve ponteiro para uma segunda global de erro; escreve `0`.
   - Retorna `-1` (`0xFFFFFFFF`).

---

## 4. Chamadas importantes

| Alvo | Papel | Observações |
|---|---|---|
| `FUN_100a8bbb(uint handle)` | Pré-operação sobre o *handle* | Retorno **descartado** — logo, não é um teste de sucesso; é efeito colateral (inferência) |
| `FUN_100a4d3a(uint, uint, uint)` | Implementação real da operação | Recebe os parâmetros originais intactos; seu retorno é o retorno da função |
| `FUN_100a8c1a(uint handle)` | Pós-operação, par simétrico de `FUN_100a8bbb` | Chamada **mesmo se** `FUN_100a4d3a` falhar — não há verificação de retorno no meio |
| `FUN_1009dd1d()` | *Getter* da global de **código de erro** | Retorna ponteiro; valor gravado: `9` |
| `FUN_1009dd26()` | *Getter* da global de **informação secundária de erro** | Retorna ponteiro; valor gravado: `0` |

### Sobre o erro

O par `código = 9` / `secundário = 0` é o padrão clássico do runtime Blitz3D para **falha de *handle***: o código 9 muito provavelmente corresponde a *"Handle/objeto não encontrado"* ou *"Handle inválido"* (inferência — o número exato depende da tabela de mensagens embutida no executável). O `0` gravado na segunda global sugere "sem linha de origem" ou "sem subcódigo" (inferência).

O retorno `-1` em vez de `0` reforça a leitura de valor-sentinel de falha, típico de comandos que devolvem um resultado numérico ao script.

---

## 5. Pontos de atenção

- **Sem verificação de retorno no meio:** se `FUN_100a4d3a` puder abortar/lançar, `FUN_100a8c1a` não será executada — potencial vazamento de *lock* (inferência; depende do comportamento de `FUN_100a4d3a`).
- **`DAT_1016a5a0` é um limite, não uma garantia:** entradas dentro do limite ainda podem estar inativas; por isso existe o segundo teste (bit 0).
- **Aritmética sem sinal:** `param_1` é tratado como `uint`; não há risco de índice negativo, mas handles gigantes são cortados pela primeira comparação.
- **Nenhum efeito colateral visível** além das duas globais de erro no caminho de falha.

---

## 6. Pseudocódigo limpo

```c
/* ------------------------------------------------------------------
 * Tabela global de entradas (handles), paginada em blocos de 32.
 *   DAT_1016a5a0 -> total de entradas alocadas (limite superior)
 *   DAT_1016a4a0 -> array de ponteiros para blocos de 32 entradas
 *   sizeof(TEntrada) == 0x24 (36 bytes)
 * ------------------------------------------------------------------ */

typedef struct {
    /* 0x00 */ uint   campo0;       // não usado nesta função
    /* 0x04 */ byte   flags;        // bit0 = entrada ativa/valida
    /* 0x05 */ byte   resto[0x1F];
} TEntrada;

int FUN_100a4cd5(uint handle, uint arg2, uint arg3)
{
    uint  resultado;
    byte *flags;

    /* --- 1) limite superior + 2) localizar a entrada --- */
    if (handle < DAT_1016a5a0) {
        flags = (byte *)DAT_1016a4a0[handle >> 5]   // bloco
              + 4                                   // offset dos flags
              + (handle & 0x1F) * 0x24;             // entrada dentro do bloco

        /* --- 3) entrada marcada como ativa? --- */
        if ((*flags & 1) != 0) {
            FUN_100a8bbb(handle);                    // pre-op (lock/prepara)
            resultado = FUN_100a4d3a(handle, arg2, arg3);  // operacao real
            FUN_100a8c1a(handle);                    // pos-op (unlock/libera)
            return resultado;
        }
    }

    /* --- 7) handle invalido: registra erro e devolve -1 --- */
    *FUN_1009dd1d() = 9;   // codigo de erro (provavel: handle invalido)
    *FUN_1009dd26() = 0;   // informacao secundaria (linha/subcodigo)
    return -1;
}
```

---

## 7. Resumo em uma frase

`FUN_100a4cd5` é um *wrapper* de acesso a *handle*: valida o índice contra a tabela paginada em blocos de 32 entradas de 36 bytes (checando limite em `DAT_1016a5a0` e o bit 0 dos flags em `+4` da entrada), e, se válido, envolve a chamada real a `FUN_100a4d3a` com `FUN_100a8bbb`/`FUN_100a8c1a`; caso contrário, grava o código de erro `9` (com secundário `0`) e retorna `-1`.