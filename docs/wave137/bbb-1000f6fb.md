# Relatório de Análise — `FUN_1000f6fb`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x1000F6FB` |
| Assinatura Ghidra | `void __fastcall FUN_1000f6fb(int param_1)` |
| Nome provável | `Objeto_Destruir` / `LiberarObjeto` **(inferência)** |
| Convenção | `__fastcall` → primeiro argumento em registrador (típico de `this` em thiscall/msfastcall) **(inferência)** |
| Retorno | `void` |

**Natureza da função:** padrão clássico de **destrutor / rotina de liberação de recurso**. Ela (a) notifica um iterador/callback, (b) libera e desanexa um ponteiro interno, (c) decrementa um contador global e (d) libera o recurso global quando a contagem zera.

---

## 2. Parâmetros

| Parâmetro | Tipo real | Descrição |
|---|---|---|
| `param_1` | `TObjeto*` | Ponteiro para a estrutura do objeto (`this`). Não é validado contra `NULL` em nenhum ponto — a função **pressupõe objeto válido** (inferência). |

### Estrutura manipulada (offsets observados)

| Offset | Uso nesta função | Observação |
|---|---|---|
| `0x00` | Não lido/escrito diretamente | Apenas o ponteiro base é copiado para a pilha |
| `0x04` | **Lido** (2×) e depois **zerado** | Ponteiro de recurso; é o alvo do `free` |
| `0x08` | Não tocado | Desconhecido |
| `0x0C` | **Zerado** | Escalar (inteiro/flag/contador) — papel exato desconhecido |

> Estrutura inferida:
> ```c
> typedef struct {
>     /* 0x00 */ void *v0;   // não usado aqui
>     /* 0x04 */ void *recurso; // ponteiro liberado
>     /* 0x08 */ int   v8;      // não usado aqui
>     /* 0x0C */ int   vC;      // zerado
> } TObjeto;
> ```

---

## 3. Globais / Estado compartilhado

| Símbolo | Tipo | Papel provável |
|---|---|---|
| `DAT_100FA998` | `void*` | Ponteiro global de "recurso ativo/corrente" **(inferência)** — é lido, zerado e depois liberado |
| `DAT_100FA99C` | `int` | Contador de referências / profundidade de aninhamento **(inferência)** — é decrementado e testado contra zero |

Os dois formam um par **ponteiro + contagem**, típico de um recurso singleton com contagem de usuários (buffer temporário, canal, transação, seção crítica etc.).

---

## 4. Chamadas importantes

| Alvo | Argumentos visíveis | Papel provável |
|---|---|---|
| `FUN_1000F7B9` | `(&local_8, obj->recurso, obj->recurso)` | Callback/iteração com **ponteiro de contexto** na pilha. Os dois últimos argumentos são **idênticos** — pode ser par (início, fim), par (item, item) ou o descompilador pode ter colapsado duas leituras distintas **(inferência)** |
| `FUN_10069565` | `obj->recurso` e, mais tarde, `g_ativo` | **Liberador de memória / release** — chamada duas vezes em ponteiros diferentes **(inferência forte: mesma função usada em dois caminhos de free)** |
| `FUN_100694B4` | *(nenhum argumento visível)* | Finalização de estado/seção; possivelmente "unlock" ou "fim de contexto" **(inferência)** |
| `FUN_10069550` | *(nenhum argumento visível)* | Limpeza auxiliar executada **antes** do free do global **(inferência)** |

> Observação: `FUN_100694B4` e `FUN_10069550` aparecem sem argumentos no pseudocódigo, mas isso pode ser apenas ausência de leitura de registradores pelo descompilador (esses helpers podem ler globais ou usar a pilha internamente).

---

## 5. Passo a passo

1. **Empilha o contexto.** `local_8 = param_1` — grava o ponteiro do objeto em uma variável local e passa `&local_8` para `FUN_1000F7B9`, junto com `obj->recurso` duas vezes. Isso configura o padrão *callback + contexto* (o callee pode dereferenciar `*(&local_8)` para recuperar o objeto).
2. **Libera o recurso interno.** `FUN_10069565(obj->recurso)` — libera o ponteiro armazenado em `+0x04`.
3. **Desanexa.** Zera `obj->recurso` (`+0x04`) e `obj->vC` (`+0x0C`), evitando uso posterior e double-free do campo.
4. **Finaliza estado.** Chama `FUN_100694B4()` sem argumentos visíveis.
5. **Salva o global e decrementa a contagem.**
   - `iVar1 = DAT_100FA998` (guarda o ponteiro global atual);
   - `DAT_100FA99C -= 1`.
6. **Testa se a contagem zerou.**
   - Se `DAT_100FA99C == 0`: zera `DAT_100FA998` e marca `iVar2 = iVar1` (o ponteiro salvo vira "pendente de liberação").
   - Caso contrário: `iVar2 = 0` (nada a liberar).
7. **Limpeza auxiliar.** Chama `FUN_10069550()`.
8. **Libera o global retido.** Se `iVar2 != 0`, chama `FUN_10069565(iVar2)`.
9. **Retorna** (`void`).

---

## 6. Pseudocódigo limpo

```c
// Globais (inferência de papel)
void *g_recurso_ativo;   // DAT_100FA998
int   g_contagem;        // DAT_100FA99C

// Helpers (nomes inferidos)
void  iterar_com_contexto(void **ctx, void *a, void *b); // FUN_1000F7B9
void  liberar(void *p);                                  // FUN_10069565
void  finalizar_secao(void);                             // FUN_100694B4
void  limpeza_aux(void);                                 // FUN_10069550

typedef struct {
    /* 0x00 */ void *v0;
    /* 0x04 */ void *recurso;
    /* 0x08 */ int   v8;
    /* 0x0C */ int   vC;
} TObjeto;

void Objeto_Destruir(TObjeto *obj)
{
    void *pendente;   // iVar2
    void *salvo;      // iVar1

    // (1) Notifica/iteração passando o objeto como contexto
    iterar_com_contexto(&obj, obj->recurso, obj->recurso);

    // (2)+(3) Libera e desanexa o recurso interno
    liberar(obj->recurso);
    obj->recurso = NULL;
    obj->vC      = 0;

    // (4) Finaliza estado/seção
    finalizar_secao();

    // (5) Salva o global e decrementa a contagem
    salvo      = g_recurso_ativo;
    g_contagem = g_contagem - 1;

    // (6) Se a contagem zerou, o global vira candidato a liberação
    pendente = NULL;
    if (g_contagem == 0) {
        g_recurso_ativo = NULL;
        pendente        = salvo;
    }

    // (7) Limpeza auxiliar
    limpeza_aux();

    // (8) Libera o global retido, se houver
    if (pendente != NULL)
        liberar(pendente);
}
```

---

## 7. Observações, riscos e pontos em aberto

- **Sem validação de `NULL`:** nem `obj` nem `obj->recurso` são checados antes do uso. Se `obj->recurso` puder ser `NULL`, `FUN_10069565` precisa tolerar `NULL` internamente (comum em allocators) — **(inferência)**.
- **Contador pode ficar negativo:** `DAT_100FA99C` é decrementado sem guarda inferior. Chamadas desbalanceadas de "incremento/decremento" levariam a `g_contagem < 0`, e o teste `== 0` nunca dispararia → **vazamento do global**.
- **Ordem do free do global:** o ponteiro global é **zerado antes** de `FUN_10069550()` e do `free`, o que é seguro (evita reentrância/usar-após-liberar), mas significa que qualquer código chamado em `FUN_10069550()` já enxerga `g_recurso_ativo == NULL`.
- **Dois `free` distintos:** um do campo `+0x04` do objeto e outro do global. Não há evidência de que sejam o mesmo ponteiro; se forem, haveria double-free — o que sugere que são recursos diferentes **(inferência)**.
- **`FUN_1000F7B9` com argumentos duplicados:** o par `(X, X)` é suspeito; vale reexaminar o assembly para confirmar se não há duas leituras de offsets distintos (ex.: `+0x04` e `+0x08`) colapsadas pelo descompilador.
- **Natureza do recurso:** pelo padrão (objeto com ponteiro liberável + contador global de instância), candidatos plausíveis são buffer temporário, canal/stream, transação de lista ou seção crítica do runtime Blitz3D — **nenhum confirmado** apenas por este trecho.