# Relatório de Análise — `FUN_100ce1c7`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x100CE1C7` |
| Nome atual (Ghidra) | `FUN_100ce1c7` |
| Nome provável | `ConsultarRegistroIndiceAtual` / `ObterEntradaListaAtiva` **(inferência)** |
| Assinatura | `uint FUN_100ce1c7(uint param_1)` |
| Retorno | `uint` (repassa diretamente o resultado de `FUN_100cdfdd`) |
| Origem | Módulo de jogo Blitz3D (BBB3D / Casa dos Artistas) |

**Justificativa do nome:** a função seleciona **uma** entrada de uma lista global usando um índice guardado na própria estrutura, valida essa lista por uma flag, copia a entrada para um buffer local e encadeia o resultado em outra função de consulta. O padrão é típico de "resolver a entrada ativa/corrente de uma lista" **(inferência)**.

---

## 2. Parâmetros

| Parâmetro | Tipo | Uso observado | Observação |
|---|---|---|---|
| `param_1` | `uint` | Passado sem modificação a `FUN_100cdfdd` como 2º argumento | Não é lido nem testado nesta função. Pode ser um ID, um hash, um ponteiro para string ou um valor de comparação **(inferência)** |

Não há parâmetros de saída visíveis; todo o efeito colateral visível é a escrita em `DAT_101337d8`.

---

## 3. Globais e estruturas (offsets)

### 3.1 `PTR_DAT_1011b8c4` — ponteiro para a estrutura de lista (chamada aqui de `g_mgr`)

Ponteiro global que aponta para uma estrutura gerenciadora. Campos usados **nesta** função:

| Offset | Tamanho | Tipo | Semântica provável |
|---|---|---|---|
| `+0x00 … +0x9F` | — | — | Não tocado nesta função |
| `+0xA0` | 4 | `int` (com sinal) | **Índice corrente** da entrada a usar. Valor negativo ⇒ tratado como `0` **(inferência)** |
| `+0xA4` | 4 | `int` | **Flag de validade/inicialização**. `0` ⇒ lista vazia/não pronta |
| `+0xA8` | N × `0x50` | array | **Vetor de registros**, stride fixo de `0x50` (80 bytes) por entrada |

> Observação: `0xA8 - 0xA0 = 8`, ou seja, há 4 bytes (`+0xA4`) entre o índice e o início do vetor — layout consistente com `{ int indice; int flag; Registro itens[]; }`.

### 3.2 `DAT_101337d8` — código de estado/erro global

| Offset | Tamanho | Semântica |
|---|---|---|
| `0x101337D8` | 1 ou 4 bytes (indefinido) | Recebe o valor constante `3` no caminho de falha. Provável "último erro" / "estado da operação" **(inferência)** |

### 3.3 `local_104` — buffer de pilha

| Item | Valor |
|---|---|
| Tamanho | 256 bytes (`0x100`) |
| Uso | Destino de `FUN_100d1c44`; lido por `FUN_100cdfdd` |
| Observação | O registro de origem tem apenas `0x50` bytes, mas o buffer tem `0x100` — sugere que `FUN_100d1c44` **não** é um `memcpy` simples, e sim um construtor/serializador/formatação de estrutura maior **(inferência)** |

---

## 4. Passo a passo

1. **Pré-condição / sincronização**
   Chama `FUN_100c3127()` sem argumentos recuperados pelo descompilador. Pelo posicionamento (antes de qualquer acesso à estrutura global), trata-se de um *lock*, de um *refresh* de estado ou de um "obter contexto atual" **(inferência)**.

2. **Validação da lista**
   Lê `*(int*)(g_mgr + 0xA4)`. Se for `0`:
   - Grava `DAT_101337d8 = 3` (código de falha);
   - Retorna `(uint)g_mgr & 0xFFFFFF00` — **retorno anômalo**, ver §6.

3. **Cálculo do índice seguro**
   Lê `*(int*)(g_mgr + 0xA0)`:
   - Se `< 0` → usa índice `0` (clamp inferior);
   - Caso contrário → usa o próprio valor como índice.

4. **Endereçamento do registro**
   `registro = g_mgr + 0xA8 + indice * 0x50`.
   Não há verificação de limite superior contra o tamanho do vetor — potencial leitura fora dos limites se `+0xA0` for grande **(observação de robustez, não de correção)**.

5. **Cópia/construção do buffer local**
   `FUN_100d1c44(local_104, registro)` — materializa o registro (ou uma projeção dele) no buffer de 256 bytes da pilha.

6. **Consulta final**
   `return FUN_100cdfdd(local_104, param_1)` — o valor retornado por esta função é exatamente o retornado por ela; não há pós-processamento.

---

## 5. Chamadas importantes

| Função | Papel provável | Confiança |
|---|---|---|
| `FUN_100c3127()` | Pré-condição: lock, atualização de estado ou obtenção de contexto | Média **(inferência)** |
| `FUN_100d1c44(dst, src)` | Copia/serializa/formata o registro de `0x50` bytes para o buffer de `0x100` bytes | Média **(inferência)** |
| `FUN_100cdfdd(buf, param_1)` | Consulta/comparação/resolução que consome o buffer e devolve o resultado final | Baixa-média **(inferência)** |

Nenhuma das três tem assinatura confirmada; os protótipos acima foram deduzidos apenas dos argumentos visíveis.

---

## 6. Ponto suspeito: retorno no caminho de falha

```c
return (uint)PTR_DAT_1011b8c4 & 0xffffff00;
```

O caminho de erro devolve o **próprio endereço do global** com o byte de baixa ordem zerado, e não um código de erro coerente com o `3` gravado em `DAT_101337d8`. Hipóteses, em ordem de plausibilidade:

1. **Artefato de descompilação** — o binário devolve algo em `EAX` que o Ghidra associou incorretamente ao global (ex.: `lea eax, [global]` seguido de `and eax, 0FFFFFF00h`, ou um valor já mascarado em registrador reaproveitado). **(inferência mais provável)**
2. **Handle/tag** — o retorno é um *handle* onde o byte baixo é uma tag/flag de tipo, e o código zera essa tag para indicar "inválido". **(inferência)**
3. Como `PTR_DAT_1011b8c4` é um global alinhado, o `& 0xFFFFFF00` é, na prática, um *no-op* — o que reforça a hipótese 1.

**Recomendação:** inspecionar o assembly em `0x100CE1C7` no ramo de falha antes de confiar nesse retorno.

---

## 7. Pseudocódigo limpo

```c
/* Estrutura global apontada por PTR_DAT_1011b8c4 (nome provisório: g_mgr) */
typedef struct {
    /* 0x00 .. 0x9F : não usado nesta função            */
    int  indice;      /* +0xA0 : índice corrente (<0 => usa 0) */
    int  valido;      /* +0xA4 : flag de validade da lista     */
    /* +0xA8 : Registro itens[]  — stride 0x50 bytes        */
} TLista;

uint FUN_100CE1C7(uint param_1)
{
    TLista *g_mgr   = (TLista *)PTR_DAT_1011b8c4;
    byte    buffer[256];          /* local_104 */
    byte   *registro;
    int     idx;

    /* 1. Pré-condição: lock / refresh de estado (inferência) */
    FUN_100C3127();

    /* 2. Lista não inicializada ou vazia */
    if (g_mgr->valido == 0) {
        DAT_101337D8 = 3;                       /* código de estado/erro */
        return (uint)g_mgr & 0xFFFFFF00;        /* retorno anômalo — ver §6 */
    }

    /* 3. Índice seguro: negativo é clampado para 0 */
    idx = g_mgr->indice;
    if (idx < 0)
        idx = 0;

    /* 4. Registro de 0x50 bytes na posição idx */
    registro = ((byte *)g_mgr + 0xA8) + idx * 0x50;

    /* 5. Materializa o registro no buffer local de 0x100 bytes */
    FUN_100D1C44(buffer, registro);

    /* 6. Consulta final; resultado repassado sem alteração */
    return FUN_100CDFDD(buffer, param_1);
}
```

---

## 8. Resumo das inferências

| # | Inferência | Confiança |
|---|---|---|
| 1 | `PTR_DAT_1011b8c4` aponta para uma estrutura com vetor de registros de 80 bytes em `+0xA8` | Alta (derivada do stride) |
| 2 | `+0xA4` é flag de validade; `+0xA0` é índice (não contagem) | Média |
| 3 | `DAT_101337d8 = 3` é código de erro/estado | Média |
| 4 | `FUN_100C3127` é lock/refresh de contexto | Média |
| 5 | `FUN_100D1C44` copia/serializa (não é `memcpy` puro, dado o buffer de `0x100` vs registro de `0x50`) | Média |
| 6 | `FUN_100CDFDD` é a consulta efetiva que consome `param_1` | Baixa-média |
| 7 | O retorno mascarado no ramo de falha é artefato de descompilação | Média |

**Riscos observados:** ausência de checagem de limite superior em `+0xA0` (leitura potencial fora do vetor) e dependência de `PTR_DAT_1011b8c4` não ser nulo — a função o desreferencia sem validação.