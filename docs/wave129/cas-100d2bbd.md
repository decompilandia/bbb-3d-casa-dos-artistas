# Relatório de Análise — `FUN_100d2bbd`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x100D2BBD` |
| Assinatura Ghidra | `void FUN_100d2bbd(uint *param_1)` |
| Nome provável | `LiberarRecursoSom` / `TSoundSource::Release` (destrutor de objeto de som/stream) **(inferência)** |
| Natureza | Rotina de **destruição/liberação** de um objeto ponteiro, com despacho por tag de tipo |
| Retorno | `void` (no-op quando o ponteiro é nulo) |

**Justificativa do nome (inferência):** a função é um "free" clássico — valida o ponteiro, libera sub-recursos conforme um campo de tipo e por fim libera o próprio objeto. As duas únicas strings envolvidas apontam para `F:\dev\fmod\src372\win\src\system...`, ou seja, o módulo foi compilado contra o **FMOD 3.72** (biblioteca de áudio embutida no Blitz3D). Isso reforça o contexto de áudio.

---

## 2. Parâmetros

| Parâmetro | Tipo real | Descrição |
|---|---|---|
| `param_1` | `void *` (objeto) | Ponteiro para a estrutura a ser destruída. **Aceita `NULL` com segurança** (guarda no topo). |

Não há valores de retorno nem parâmetros de saída.

---

## 3. Estrutura manipulada (offsets)

Todos os offsets em bytes; `param_1[n]` = `*(uint*)((char*)param_1 + 4*n)`.

| Offset | Campo Ghidra | Tamanho | Uso observado | Observação |
|---|---|---|---|---|
| `0x00` | `param_1[0]` | `uint` | Bits **0–3** (`& 0xF`) = **tag de tipo** da entidade. Bits 4–31 não são lidos aqui. | Os bits altos provavelmente guardam flags ou contagem de referências **(inferência)** |
| `0x04` | `param_1[1]` | `ponteiro` | Recurso interno; destruído por `FUN_1009afda` nos tipos **0** e **3** | |
| `0x08` | `param_1[2]` | `ponteiro` | Testado contra nulo e liberado por `FUN_100d2588` **somente no tipo 3** | |
| `0x0C` | `param_1[3]` | — | **Não tocado** nesta função | |
| `0x10` | `param_1[4]` | `ponteiro` | Passado como argumento ao callback global `DAT_1013a874` no tipo **2** | Nota: o índice **salta** de `[2]` para `[4]` |

### Tabela de despacho (tag = `param_1[0] & 0xF`)

| Tag | Ação |
|---|---|
| `0` | Destrói `param_1[1]` |
| `1` | Nada (cai fora dos casos) |
| `2` | Invoca callback global com `param_1[4]` |
| `3` | Destrói `param_1[1]` **e** libera `param_1[2]` se não-nulo |
| `4..15` | Nada (não tratados) |

---

## 4. Globais e estruturas externas

| Símbolo | Tipo | Papel |
|---|---|---|
| `DAT_1013a874` | `code *` (ponteiro de função global) | **Hook/callback registrado em tempo de execução**. Testado contra nulo antes do call. Recebe `param_1[4]`. Provavelmente "devolver recurso ao dono externo" ou "callback de liberação de som" **(inferência)**. |
| `s_F__dev_fmodsrc372win_src_system__1011e4bc` | `const char *` | Caminho de arquivo de build do FMOD: `F:\dev\fmod\src372\win\src\system...`. Usado como macro de arquivo em chamadas de depuração/liberação com rastreamento. |

---

## 5. Chamadas importantes

| Alvo | Argumentos | Papel provável |
|---|---|---|
| `FUN_100d3282(param_1)` | objeto | **Pré-liberação**: desanexar da lista global, decrementar referência, desbloquear ou "detach" do dono. Executada **antes** do despacho por tipo, para qualquer tipo. **(inferência)** |
| `FUN_1009afda(param_1[1])` | ponteiro interno | Destruidor/liberação do recurso interno (tipos 0 e 3). **(inferência)** |
| `FUN_100d2588(0, ptr, arquivo, linha)` | `(0, ponteiro, const char*, int)` | **Liberação com rastreamento de arquivo/linha** (estilo `SAFE_DELETE` / heap debug). O primeiro argumento é `0` nas duas chamadas — provavelmente *heap id*, *flags* ou *contexto* nulo. **(inferência)** |
| `(*DAT_1013a874)(param_1[4])` | callback | Devolução/notify ao subsistema externo. |

### Constantes de linha

| Constante | Decimal | Contexto |
|---|---|---|
| `0x17A` | **380** | Linha registrada ao liberar `param_1[2]` (tipo 3) |
| `0x18C` | **396** | Linha registrada ao liberar o próprio objeto |

---

## 6. Passo a passo

1. **Guarda de nulidade** — se `param_1 == NULL`, a função retorna imediatamente sem fazer nada.
2. **Pré-liberação** — chama `FUN_100d3282(param_1)` (desanexo/decremento de referência, inferência).
3. **Extrai a tag** — lê o dword em offset `0x00` e aplica máscara `0xF`, isolando os 4 bits inferiores.
4. **Despacha conforme a tag:**
   - **Tag 0** → destrói o recurso interno em offset `0x04` via `FUN_1009afda`.
   - **Tag 2** → verifica se o ponteiro de função global `DAT_1013a874` é válido; se for, o chama passando o ponteiro em offset `0x10`. *Nenhum* recurso é liberado localmente neste ramo — a responsabilidade é transferida ao callback.
   - **Tag 3** → destrói o recurso interno em offset `0x04`; em seguida, se o ponteiro em offset `0x08` for não-nulo, libera-o via `FUN_100d2588` registrando a linha **380**.
   - **Demais tags (1, 4–15)** → nenhum sub-recurso é liberado.
5. **Liberação final** — em **todos** os ramos (inclusive quando a tag não casou com nenhum caso), chama `FUN_100d2588(0, param_1, arquivo, 396)` para liberar o próprio objeto, registrando a linha **396**.
6. **Retorna.**

---

## 7. Observações e pontos de atenção

- **Assimetria entre os liberadores:** `param_1[1]` usa `FUN_1009afda` (sem arquivo/linha), enquanto `param_1[2]` e o próprio objeto usam `FUN_100d2588` (com arquivo/linha). Isso sugere que `FUN_1009afda` é um **destruidor** (chama dtor + libera) e `FUN_100d2588` é o **free bruto rastreado** — ou vice-versa. **(inferência)**
- **Salto de índice no tipo 2:** o código usa `param_1[4]` (offset `0x10`) e ignora `param_1[3]` (offset `0x0C`). Pode indicar um campo de *union* ou um campo que não precisa de limpeza.
- **Ausência de `default`:** tags `1` e `4..15` são silenciosamente ignoradas no despacho, mas ainda assim o objeto é liberado no passo 5. Isso é consistente com um enum parcial (só 3 dos valores são relevantes para este caminho).
- **Risco de duplo free / callback reentrante:** se `DAT_1013a874` for nulo no tipo 2, o recurso em `param_1[4]` **nunca é liberado** — possível vazamento, ou o callback é opcional por design. **(inferência)**
- **As strings são de build, não de runtime:** o caminho `F:\dev\fmod\src372\...` é literal de compilação do FMOD, o que confirma que o binário embute FMOD Ex 3.72 e que as macros de assert/free propagam `__FILE__`/`__LINE__`.

---

## 8. Pseudocódigo limpo

```c
/*
 * FUN_100d2bbd — Destruição de objeto de som/recurso (nome provável, inferência)
 *
 * Layout assumido do objeto:
 *   +0x00 : uint  tag (bits 0..3) | flags/refcount (bits 4..31)
 *   +0x04 : void* recurso interno
 *   +0x08 : void* recurso auxiliar (usado só no tipo 3)
 *   +0x0C : (não usado aqui)
 *   +0x10 : void* recurso entregue ao callback externo (tipo 2)
 */
void FUN_100d2bbd(void *obj)
{
    uint tag;

    if (obj == NULL)
        return;                                  /* no-op seguro */

    FUN_100d3282(obj);                           /* pré-liberação / desanexo (inferência) */

    tag = ((uintptr_t)obj)[0] & 0xF;             /* tag de tipo */

    switch (tag) {

    case 0:
        FUN_1009afda(((uint *)obj)[1]);          /* destruir recurso interno */
        break;

    case 2:
        if (DAT_1013a874 != NULL)                /* callback global opcional */
            ((void (*)(void *))DAT_1013a874)(((uint *)obj)[4]);
        break;                                   /* nada liberado localmente */

    case 3:
        FUN_1009afda(((uint *)obj)[1]);          /* destruir recurso interno */
        if (((uint *)obj)[2] != 0)               /* recurso auxiliar opcional */
            FUN_100d2588(0,
                         ((uint *)obj)[2],
                         s_F__dev_fmodsrc372win_src_system__1011e4bc,
                         0x17A);                 /* linha 380 */
        break;

    default:
        break;                                   /* tags 1, 4..15: sem sub-recursos */
    }

    /* Liberação do próprio objeto — executada em todos os caminhos */
    FUN_100d2588(0,
                 obj,
                 s_F__dev_fmodsrc372win_src_system__1011e4bc,
                 0x18C);                         /* linha 396 */
}
```