# FUN_1008C1FF — Relatório de Análise

> Módulo: executável base `0x10000000` (Blitz3D / BBB3D — Casa dos Artistas)
> Natureza: código nativo com frame `EBP` e indícios de SEH (Structured Exception Handling) gerado por compilador C++ (MSVC).

---

## 1. Identificação

| Campo | Valor |
|---|---|
| Endereço | `0x1008C1FF` |
| Nome atual (Ghidra) | `FUN_1008c1ff` |
| Nome provável | `CriarObjeto` / `Construtor` / `NovoTipo` — **factory + inicialização condicional de objeto** (inferência) |
| Convenção | `thiscall`/`__fastcall` com objeto devolvido em `ECX`/`EAX` (inferência, a partir de `extraout_ECX`) |
| Retorno | Ponteiro do objeto criado (`extraout_ECX`) |

**Justificativa do nome:** a função aloca/cria um bloco, inicializa campos de tipo (vtable/descritor), grava um ponteiro de rotina em destino calculado e devolve o ponteiro. É o padrão clássico de *construtor* ou *fábrica de objeto* em runtime C++.

---

## 2. Assinatura provável

A assinatura decompilada é `void`, mas a função **lê `[EBP+0xC]`**, logo recebe ao menos um argumento de pilha.

```c
// Assinatura provável (inferência):
TObj* FUN_1008C1FF(int bCondicao);   // bCondicao em [EBP+0xC]
```

- `[EBP+0x08]` → 1º argumento de pilha (não usado aqui)
- `[EBP+0x0C]` → **argumento de condição** (não usado em nenhum outro ponto)

Se `this`/objeto vier em `ECX`, então `[EBP+0xC]` é o **2º argumento** (1º da pilha). (inferência)

---

## 3. Mapa de pilha (locais)

| Offset | Tamanho | Uso provável |
|---|---|---|
| `[EBP-0x14]` | 4 | Cópia do ponteiro do objeto (guardado para cleanup/destrutor em escopo de exceção) (inferência) |
| `[EBP-0x10]` | 4 | **Flag booleana** — "objeto inicializado no ramo condicional" (`0` → `1`) |
| `[EBP-0x0C]` | 4 | **Registro SEH** — ponteiro do handler/exception list salvo no prólogo |
| `[EBP-0x08]` | 4 | Não referenciado no trecho decompilado (possível padding ou local de outro escopo) |
| `[EBP-0x04]` | 4 | Inteiro auxiliar, zerado apenas no ramo `if` |

> `unaff_EBP` indica que o descompilador perdeu o rastreamento do frame pointer; todos os offsets acima são relativos ao `EBP` da função.

---

## 4. Estruturas e globais referenciados

### Dados (região `.rdata`/`.text` compacta — os três endereços ficam a 0x1C bytes de distância)

| Símbolo | Endereço | Interpretação |
|---|---|---|
| `DAT_10100D7C` | `0x10100D7C` | Bloco de dados gravado no offset `0x00` do objeto → **provável vtable ou descritor de tipo/classe** (inferência) |
| `PTR_FUN_10100D70` | — | Ponteiro para código em `0x10100D70` → gravado no offset `0x08` do objeto (provável **callback/handler/método**) (inferência) |
| `PTR_LAB_10100D60` | — | Ponteiro para rótulo/código em `0x10100D60` → valor escrito na escrita indireta final (inferência) |

### Layout do objeto (offsets derivados diretamente do código)

| Offset | Origem no decompilado | Conteúdo |
|---|---|---|
| `0x00` | `*extraout_ECX` | Ponteiro para bloco de tipo/vtable (`DAT_10100D7C`) |
| `0x04` | *(via `*p + 4`)* | Lido como inteiro — **deslocamento/ajuste** usado na escrita indireta |
| `0x08` | `extraout_ECX[2]` | Ponteiro de função (`PTR_FUN_10100D70`) |
| `0x2C` | `extraout_ECX[0xb]` | Inteiro, zerado (`0x0B * 4 = 0x2C`) |

> **Atenção:** os offsets `0x08` e `0x2C` só são escritos **dentro do ramo `if`**. Fora dele, o objeto mantém os valores deixados por `FUN_10099A6C`.

---

## 5. Passo a passo

1. **`FUN_10099A6C()`** — chamada sem argumentos visíveis (o descompilador perdeu-os). O resultado aparece em `ECX` (`extraout_ECX`). **Provável alocação/criação do objeto** (`operator new` + construtor, ou allocator do runtime Blitz3D). (inferência)

2. **`[EBP-0x14] = ECX`** — o ponteiro do objeto é copiado para um local da pilha. Isso é típico de código que precisa **liberar/destruir o objeto em caso de exceção** (coerente com a presença do registro SEH em `[EBP-0xC]`). (inferência)

3. **`[EBP-0x10] = 0`** — zera a flag de "ramo especial tomado".

4. **`if ([EBP+0xC] != 0)`** — testa o argumento de condição.

5. **Ramo verdadeiro** (inicialização "com tipo especial"):
   - `obj->0x00 = &DAT_10100D7C` — instala o bloco de tipo/vtable.
   - `obj->0x2C = 0` — zera campo inteiro.
   - `obj->0x08 = &PTR_FUN_10100D70` — instala ponteiro de função/handler.
   - `[EBP-0x10] = 1` — marca a flag.
   - `[EBP-0x04] = 0` — zera auxiliar.

6. **Escrita indireta (fora do `if`, sempre executada):**
   ```
   destino = (int)( *(int*)( *(int*)obj + 4 ) ) + (int)obj
   *destino = &PTR_LAB_10100D60
   ```
   Ou seja: lê o inteiro armazenado no offset `+4` do bloco apontado por `obj[0x00]`, soma o endereço do próprio objeto e grava ali o ponteiro `PTR_LAB_10100D60`.
   
   Interpretações possíveis (todas **inferência**):
   - **(a)** Instalação de um **ponteiro de callback/handler** dentro do objeto, cujo deslocamento é fornecido pelo descritor de tipo — padrão de "virtual table patching" ou de registro de método.
   - **(b)** **Ajuste de `this` em herança múltipla**: o valor em `descritor+4` seria um *base-class displacement*, e a escrita posicionaria um ponteiro de vtable no sub-objeto correspondente.
   - **(c)** Escrita em **tabela de despacho** indexada por deslocamento.
   
   A leitura `(a)` é a mais consistente com o restante do padrão.

7. **`FUN_1008B713()`** — segunda chamada auxiliar, executada após a instalação do ponteiro. **Provável finalização do registro/inicialização** do objeto (ex.: inserção em lista global, incremento de contador, chamada de método virtual). (inferência)

8. **`ExceptionList = *(void**)([EBP-0xC])`** — encerramento de escopo. Duas leituras:
   - **(preferencial)** Epílogo SEH: restauração da cadeia de handlers (`fs:[0]`) a partir do registro salvo em `[EBP-0xC]`. (inferência)
   - **(alternativa)** Armazenamento real em uma variável global chamada `ExceptionList`, caso o símbolo exista na base de símbolos do projeto.

9. **`return ECX`** — devolve o ponteiro do objeto.

---

## 6. Chamadas importantes

| Alvo | Papel provável | Confiança |
|---|---|---|
| `FUN_10099A6C` | Alocador/criador do objeto — devolve ponteiro em `ECX` | Média (inferência) |
| `FUN_1008B713` | Finalizador/registrador — executado após instalar o handler | Baixa (inferência) |
| `FUN_10100D70` (via `PTR_FUN_10100D70`) | Rotina/handler gravada no offset `0x08` | Média |
| `0x10100D60` (via `PTR_LAB_10100D60`) | Rotina/rótulo gravado na escrita indireta | Média |

---

## 7. Pontos em aberto

- **`FUN_10099A6C` e `FUN_1008B713` aparecem sem argumentos** no decompilado — os registradores de argumento (`EAX`/`ECX`/pilha) foram perdidos. É necessário reanalisar com as entradas/saídas de registrador corretas (`ECX` como saída) para confirmar as assinaturas.
- O significado exato de `*(int*)(obj[0] + 4)` (deslocamento vs. ponteiro de função) não é determinável só por esta função; conviene inspecionar o conteúdo de `0x10100D7C` e os bytes em `0x10100D60`–`0x10100D80`.
- Não há confirmação de se `DAT_10100D7C` é vtable MSVC (nesse caso haveria entradas em `vtable[-1]` = `CompleteObjectLocator`) ou descritor próprio do runtime Blitz3D.
- O ramo `if` **não** inicializa os offsets `0x04` e `0x08` fora dele, mas a escrita indireta do passo 6 **sempre** lê `obj[0]+4` — o que implica que `FUN_10099A6C` já deixa `obj[0x00]` válido mesmo no ramo falso. (inferência)

---

## 8. Pseudocódigo limpo

```c
/* ------------------------------------------------------------------
 * FUN_1008C1FF  (0x1008C1FF)
 * Factory/construtor com inicialização condicional e escrita indireta
 * de ponteiro de handler. Contém frame SEH.  (análise inferida)
 * ------------------------------------------------------------------ */

typedef struct TObj {
    void *campo_00;   /* 0x00 : bloco de tipo / vtable            */
    int   campo_04;   /* 0x04 :