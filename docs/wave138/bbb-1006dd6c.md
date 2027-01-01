# Relatório de Análise — `FUN_1006dd6c`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x1006DD6C` |
| Nome atual (simbólico) | `FUN_1006dd6c` |
| Nome provável | `ConsultarResultado` / `ObterParResultado` **(inferência)** |
| Tipo de função | *Wrapper* fino (encadeamento de 3 sub-rotinas + cópia de saída) |
| Convenção de chamada | Não determinável pelo protótipo; 6 argumentos → provavelmente `__cdecl` com argumentos na pilha **(inferência)** |
| Retorno | `void` (o resultado real sai por `param_1`) |

A função **não realiza lógica própria relevante**: ela apenas prepara dois buffers auxiliares, encadeia três chamadas e copia 8 bytes do buffer de resultado para o ponteiro de saída. Isso é típico de um *thunk*/adaptador de assinatura entre dois subsistemas.

---

## 2. Assinatura provável

```c
void ConsultarResultado(
    uint32 *pOut,   // param_1 — buffer de saída (8 bytes / 2 DWORDs)
    uint32  a2,     // param_2 — repassado sem alteração
    uint32  a3,     // param_3 — repassado sem alteração
    int     pCtx,   // param_4 — ponteiro para contexto/objeto (lê +0x0C)
    uint32  a5,     // param_5 — repassado sem alteração
    uint32  a6      // param_6 — repassado sem alteração
);
```

Observação: `param_2`, `param_3` e `param_5` **nunca são usados localmente** — apenas propagados para `FUN_1006F636`. Isso reforça a hipótese de adaptador de assinatura.

---

## 3. Frame de pilha / buffers locais

| Variável | Offset (rel. ao frame) | Tamanho | Papel |
|---|---|---|---|
| `local_54` | `-0x54` | 64 bytes (`0x40`) | Buffer de saída de `FUN_1007AB53` (blob/chave normalizada) |
| `local_14` | `-0x14` | 8 bytes | Buffer de saída de `FUN_1006F636` (resultado final) |
| `local_c`  | `-0x0C` | 8 bytes declarados | Buffer de saída de `FUN_1006F5DC` |
| *(lacuna)* | `-0x04` | 4 bytes | Não referenciado — padding/alinhamento ou campo não tipado pelo descompilador **(inferência)** |

> Nota: `local_c` é declarado com 8 bytes mas ocupa o intervalo `-0x0C..-0x04`, deixando um buraco de 4 bytes até o topo do frame. É comum o Ghidra subestimar o tamanho real do array; o consumo real pode ser de 12 bytes **(inferência)**.

---

## 4. Passo a passo

1. **Resolução/identificação inicial**
   `uVar1 = FUN_1006F5DC(local_c, 0x75, *(param_4 + 0x0C), param_6);`
   - Escreve um valor (e possivelmente uma string/token) em `local_c`.
   - Recebe a constante imediata `0x75` (117) como segundo argumento — provavelmente um **tipo, tag ou ID de comando/classe** **(inferência)**.
   - Lê o campo DWORD de `param_4` no offset `+0x0C` — provavelmente um **ID/handle de entidade ou objeto** **(inferência)**.
   - Repassa `param_6` como último argumento.
   - Retorna um `uint32` que alimenta a etapa seguinte.

2. **Serialização / normalização**
   `uVar1 = FUN_1007AB53(local_54, uVar1);`
   - Consome o valor produzido na etapa 1.
   - Preenche o buffer de 64 bytes `local_54`.
   - Retorna um novo `uint32` (**a variável `uVar1` é sobrescrita** — o valor anterior não é mais usado).

3. **Operação principal**
   `puVar2 = FUN_1006F636(local_14, param_2, param_3, param_4, param_5, local_54, uVar1);`
   - Recebe 7 argumentos: buffer de saída (`local_14`) + os quatro parâmetros originais + o blob de 64 bytes + o valor retornado na etapa 2.
   - Retorna um **ponteiro** para 8 bytes (que pode ser o próprio `local_14` ou um ponteiro interno do subsistema) **(inferência)**.

4. **Cópia do resultado**
   ```c
   *param_1   = *puVar2;   // bytes [0..3]
   param_1[1] = puVar2[1]; // bytes [4..7]
   ```
   Cópia literal de 8 bytes (2 DWORDs) para o saída do chamador.

---

## 5. Globais, estruturas e offsets

| Elemento | Offset / Valor | Uso observado | Hipótese |
|---|---|---|---|
| `param_4` | `+0x0C` | Única leitura de memória sobre um parâmetro | Campo DWORD de um contexto/entidade: ID, handle ou índice **(inferência)** |
| Constante | `0x75` (117) | 2º argumento de `FUN_1006F5DC` | Tipo/tag de comando, classe de objeto ou código de operação **(inferência)** |
| `local_54` | 64 B | Blob intermediário | Chave serializada, nome ou payload de tamanho fixo **(inferência)** |

**Nenhuma global é lida ou escrita diretamente nesta função.** Todo o estado trafega por parâmetros e pela pilha.

---

## 6. Chamadas importantes

| Sub-rotina | Args | Saída | Papel provável |
|---|---|---|---|
| `FUN_1006F5DC` | `(buf12, 0x75, ctx[0x0C], a6)` | `uint32` + buffer | Resolver/criar identificador ou token a partir de tipo + ID **(inferência)** |
| `FUN_1007AB53` | `(buf64, valor)` | `uint32` + buffer | Serializar, formatar ou gerar hash do valor **(inferência)** |
| `FUN_1006F636` | `(buf8, a2, a3, ctx, a5, buf64, valor)` | `uint32*` | Executar a operação de verdade e produzir o resultado de 8 bytes **(inferência)** |

### Fluxo de dados

```
param_4[0x0C] ─┐
0x75 ──────────┼─> FUN_1006F5DC ──> v1 ──> FUN_1007AB53 ──> v2 ──┐
param_6 ───────┘        │                        │               │
                    local_c                   local_54           │
                                                                 │
param_2, param_3, param_4, param_5 ──────────────────────────────┼─> FUN_1006F636 ──> ptr ──(8 B)──> *param_1
                                                                 │
                                                            local_14 (out)
```

---

## 7. Riscos e observações

- **Sem verificação de nulo**: o retorno de `FUN_1006F636` é dereferenciado sem checagem. Se a sub-rotina puder falhar retornando `NULL`, há risco de leitura inválida. **(inferência)**
- **Sem validação de `param_4`**: o acesso a `param_4 + 0x0C` é feito sem guarda; assume-se que o chamador sempre passa um ponteiro válido.
- **`uVar1` reutilizado**: o descompilador colapsou duas variáveis distintas em uma só. Semanticamente são **dois valores diferentes** (saída de `FUN_1006F5DC` e de `FUN_1007AB53`).
- **Cópia de 8 bytes** pode representar: um inteiro de 64 bits, um par `{handle, índice}`, um par `{ponteiro, tamanho}` ou dois campos independentes de uma estrutura. Não é possível distinguir apenas por esta função. **(inferência)**

---

## 8. Pseudocódigo limpo

```c
// ---------------------------------------------------------------------------
// FUN_1006DD6C  —  "ConsultarResultado" (nome provável / inferência)
//
// Wrapper que encadeia três sub-rotinas:
//   1) resolve um identificador a partir de (tipo 0x75, ctx[0x0C], a6)
//   2) serializa/normaliza esse identificador em um blob de 64 bytes
//   3) executa a operação principal e copia 8 bytes de resultado para pOut
//
// Não toca em variáveis globais; todo o estado vem por parâmetro.
// ---------------------------------------------------------------------------
void ConsultarResultado(uint32 *pOut,          // param_1: saída (8 bytes)
                        uint32  a2,            // param_2: repassado
                        uint32  a3,            // param_3: repassado
                        int     pCtx,          // param_4: contexto (lê +0x0C)
                        uint32  a5,            // param_5: repassado
                        uint32  a6)            // param_6: repassado
{
    uint8   chave[12];   // local_c  @ -0x0C  (saída de FUN_1006F5DC)
    uint8   blob[64];    // local_54 @ -0x54  (saída de FUN_1007AB53)
    uint8   res[8];      // local_14 @ -0x14  (saída de FUN_1006F636)
    uint32  v1, v2;
    uint32 *pRes;

    // Etapa 1: resolve identificador usando a tag 0x75 e o campo +0x0C do contexto
    v1 = FUN_1006F5DC(chave, 0x75, *(uint32 *)((uint8 *)pCtx + 0x0C), a6);

    // Etapa 2: serializa/normaliza o identificador em blob[64]
    v2 = FUN_1007AB53(blob, v1);

    // Etapa 3: operação principal; devolve ponteiro para 8 bytes de resultado
    pRes = FUN_1006F636(res, a2, a3, pCtx, a5, blob, v2);

    // Etapa 4: propaga o resultado de 8 bytes ao chamador
    pOut[0] = pRes[0];
    pOut[1] = pRes[1];

    return;
}
```

---

## 9. Sugestões de renomeação (todas inferências)

| Símbolo atual | Sugestão | Justificativa |
|---|---|---|
| `FUN_1006DD6C` | `ConsultarResultado` / `ObterParResultado` | Wrapper que produz 8 bytes de saída |
| `FUN_1006F5DC` | `ResolverIdentificadorPorTipo` | Recebe tag `0x75` + ID do contexto |
| `FUN_1007AB53` | `SerializarIdentificador` | Preenche blob de 64 B a partir de um valor |
| `FUN_1006F636` | `ExecutarOperacaoPrincipal` | Recebe todos os parâmetros originais + blob |
| `param_1` | `pOut` | Buffer de saída de 8 bytes |
| `param_4` | `pCtx` | Ponteiro para contexto/entidade |
| `local_54` | `blob` | Blob intermediário de 64 bytes |
| `local_c` | `chave` | Buffer auxiliar de chave/identificador |
| `local_14` | `res` | Buffer de resultado de 8 bytes |