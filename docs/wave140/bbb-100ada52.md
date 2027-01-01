# Relatório de Análise — `FUN_100ada52`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x100ADA52` |
| Nome atual (Ghidra) | `FUN_100ada52` |
| Nome provável | `Wrapper_SetValorInteiro` / `EscreverInteiroEmRecurso` (inferência) |
| Tipo | *Wrapper* fino sobre uma interface de vtable (estilo COM) |
| Convenção | `thiscall`/`cdecl` de 32 bits — `param_1` é tratado como ponteiro de contexto, não como `this` |
| Retorno | `int` — código de status (≥ 0 sucesso, < 0 erro) |

**Natureza da função:** é um encapsulamento de alto nível que (a) obtém um objeto de interface a partir de `param_1`, (b) invoca dois métodos sequenciais dessa interface e (c) libera o objeto antes de retornar. É um padrão clássico de "abrir → operar → fechar".

---

## 2. Parâmetros

| Parâmetro | Tipo Ghidra | Interpretação provável |
|---|---|---|
| `param_1` | `undefined4` | Ponteiro para o objeto/contexto de origem (handle, recurso, arquivo ou stream) do qual a interface é obtida (inferência) |
| `param_2` | `undefined4` | Valor inteiro a ser gravado/definido. **Não** é passado por valor à interface: é tomada a endereço (`&param_2`) |
| `param_3` | `int` | Contagem/tamanho. Se `0`, o primeiro método é **pulado** (inferência) |

---

## 3. Passo a passo

1. **Inicialização** — `local_8` (ponteiro para o objeto de interface) é zerado.
2. **Obtenção do objeto** — `FUN_100ad92a(param_1, &local_8)` é chamada. A função devolve um código em `iVar1` e, por referência, preenche `local_8` com o ponteiro do objeto.
3. **Verificação de sucesso** — se `iVar1 >= 0`, entra no bloco de operação:
   - **3a.** Se `param_3 != 0`, chama o método de vtable `+0x0C` passando `param_3`, a constante `4` e `0`. O resultado sobrescreve `iVar1`.
   - **3b.** Se `iVar1 >= 0` (agora possivelmente o resultado do passo 3a), chama o método de vtable `+0x10` passando `&param_2` e a constante `4`. O resultado sobrescreve `iVar1`.
4. **Liberação** — independentemente do resultado, se `local_8 != NULL`, chama o método de vtable `+0x08` (destructor/`Release`) com `local_8` como único argumento.
5. **Retorno** — devolve `iVar1`, ou seja, o código do **último método efetivamente executado**.

---

## 4. Globais e estruturas (offsets observados)

### `DAT_100D3980`
Dado global estático passado como **2º argumento** para ambos os métodos de vtable. Hipóteses (todas inferências):
- Um GUID/IID estático identificando o tipo de recurso ou operação;
- Um descritor/estrutura de classe estática (`TStreamClass`, `TResourceType`, etc.);
- Uma tabela de constantes de configuração compartilhada.

> Não é possível determinar seu conteúdo apenas por esta função — seria necessário inspecionar os bytes em `0x100D3980`.

### Layout de vtable inferido do objeto em `local_8`

| Offset | Uso observado nesta função | Observação |
|---|---|---|
| `+0x00` | não chamado aqui | Provável `QueryInterface` (inferência) |
| `+0x04` | não chamado aqui | Provável `AddRef` (inferência) |
| `+0x08` | **Chamado** — `(**(code**)(*local_8 + 8))(local_8)` | Chamado sem argumentos extras ⇒ forte indício de `Release`/`Destroy` (inferência) |
| `+0x0C` | **Chamado** — 8 argumentos | Método "pré-operação": reserva/define tamanho/posiciona (inferência) |
| `+0x10` | **Chamado** — 7 argumentos | Método "operação final": grava/define o valor (inferência) |

A presença de `Release` no offset `+0x08` com os slots `0x00`/`0x04` livres é a assinatura canônica de `IUnknown`, o que sustenta a leitura de que se trata de um objeto COM-like.

### Constante `4`
Aparece como penúltimo argumento em **ambas** as chamadas. Interpretações plausíveis (inferência):
- `sizeof(int)` — o tamanho do elemento sendo manipulado;
- Um código de tipo/flag (ex.: "inteiro de 32 bits").

---

## 5. Chamadas importantes

| Alvo | Papel |
|---|---|
| `FUN_100ad92a(param_1, &local_8)` | Fábrica/obtenção do objeto de interface. Retorna status e preenche o ponteiro via saída por referência. É a única dependência externa real da função. |
| `vtable[0x0C]` | Método condicional (executado só se `param_3 != 0`). |
| `vtable[0x10]` | Método principal (executado se a etapa anterior não falhou). |
| `vtable[0x08]` | Destruição/liberação — sempre executada se o objeto foi alocado. |

---

## 6. Casos-limite e peculiaridades

- **`param_3 == 0`:** o método `+0x0C` é pulado, mas `iVar1` **mantém** o valor de `FUN_100ad92a` (que é ≥ 0), portanto o método `+0x10` **ainda é executado**. Isso indica que `param_3 == 0` é um caminho legítimo, não um erro.
- **Falha em `FUN_100ad92a`:** se retornar `< 0`, ambas as operações são puladas, mas o `Release` **é executado caso `local_8` tenha sido preenchido**. Isso sugere que a fábrica pode alocar o objeto mesmo retornando erro — a liberação é defensiva e correta.
- **Reuso de `iVar1`:** o código de retorno é o do último método executado, não um status agregado. Se `param_3 == 0` e `+0x10` succeeding, o retorno é o de `+0x10`.
- **`&param_2`:** o endereço de um parâmetro da pilha é repassado à interface. Isso implica que a interface **lê** o valor durante a chamada (e não o retém para depois), pois o slot pilha pode ser reutilizado após o retorno.
- **Argumentos `0` intermediários:** os três `0` entre `&DAT_100D3980` e o dado final são provavelmente campos opcionais (flags, ponteiros de saída, reservado) — inferência baseada apenas na posição.

---

## 7. Pseudocódigo limpo

```c
/*
 * Wrapper: obtém uma interface a partir de param_1, executa duas operações
 * sequenciais (definir tamanho/contagem e gravar valor) e libera o objeto.
 *
 * param_1 : contexto/origem de onde a interface é obtida
 * param_2 : valor inteiro a ser gravado/definido
 * param_3 : contagem/tamanho; se 0, a primeira operação é ignorada
 * retorno : código de status do último método executado (>=0 ok, <0 erro)
 */
int FUN_100ada52(void *param_1, int param_2, int param_3)
{
    void *objeto = NULL;      /* interface obtida em FUN_100ad92a */
    int   status;

    /* 1. Obtém/cria o objeto de interface */
    status = FUN_100ad92a(param_1, &objeto);

    if (status >= 0) {

        /* 2. Operação condicional: só se houver contagem/tamanho */
        if (param_3 != 0) {
            status = (*(int (__cdecl **)(void))(*(int **)objeto + 0x0C))(
                          objeto,
                          &DAT_100D3980,   /* descritor/GUID estático */
                          0, 0, 0,
                          param_3,         /* contagem/tamanho */
                          4,               /* tamanho do elemento (inferência) */
                          0);
        }

        /* 3. Operação principal: grava o valor */
        if (status >= 0) {
            status = (*(int (__cdecl **)(void))(*(int **)objeto + 0x10))(
                          objeto,
                          &DAT_100D3980,
                          0, 0, 0,
                          &param_2,        /* endereço do valor */
                          4);
        }
    }

    /* 4. Liberação incondicional (se o objeto foi criado) */
    if (objeto != NULL) {
        (*(int (__cdecl **)(void))(*(int **)objeto + 0x08))(objeto);  /* Release */
    }

    return status;
}
```

---

## 8. Resumo das inferências

| Afirmação | Confiança |
|---|---|
| `local_8` é um objeto COM-like com vtable | Alta (offsets `+0x08`/`+0x0C`/`+0x10` coerentes) |
| `vtable+0x08` é `Release`/`Destroy` | Alta (chamado sem args extras, no caminho de saída) |
| `FUN_100ad92a` é fábrica/obtenção de interface | Alta (assinatura `in, out ponteiro`) |
| `param_3` é contagem/tamanho e `0` é caminho válido | Média |
| Constante `4` = `sizeof(int)` ou código de tipo | Média |
| `DAT_100D3980` é GUID/descritor estático | Baixa — requer inspeção da memória em `0x100D3980` |
| Semântica exata dos métodos `+0x0C` e `+0x10` (ex.: `SetSize`+`Write` vs. `Reserve`+`Set`) | Baixa — seria necessário resolver a vtable concreta e disassemblar os destinos |