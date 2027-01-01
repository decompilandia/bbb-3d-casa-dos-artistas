# Relatório de Análise — `FUN_10013bbe`

## 1. Identificação

| Item | Valor |
|---|---|
| Endereço | `0x10013BBE` |
| Nome atual (Ghidra) | `FUN_10013bbe` |
| Nome provável | `ConsultarRegiao` / `TestePontoRegiao` — *wrapper* de consulta com valores padrão (inferência) |
| Convenção | `__thiscall`/`cdecl` misto — `param_1` tratado como ponteiro `this` (inferência) |
| Retorno | `undefined1` → **bool** (1 byte, típico de `bool` MSVC) |
| Tipo C++ provável | `bool __thiscall Classe::Metodo(void* a, void* b, int x, int y)` (inferência) |

**Justificativa do nome:** a função resolve dois valores "padrão" a partir do objeto quando os parâmetros chegam negativos, repassa tudo a um método de um objeto global e converte o resultado em `bool`, lançando exceção em caso de falha. Esse padrão é característico de uma *consulta/verificação* (hit-test, teste de região, verificação de conteúdo) com parâmetros opcionais.

---

## 2. Assinatura provável

```c
// Assinatura reconstruída (inferência nos nomes e tipos)
bool FUN_10013bbe(void* this,        // param_1: objeto (this)
                  undefined4 p2,     // param_2: argumento A (não inspecionado)
                  undefined4 p3,     // param_3: argumento B (não inspecionado)
                  int p4,            // param_4: valor X / largura (sentinela: < 0)
                  int p5);           // param_5: valor Y / altura (sentinela: < 0)
```

### Parâmetros

| Parâmetro | Papel observado | Observações |
|---|---|---|
| `param_1` | Ponteiro `this` | Lido apenas nos offsets `+0xC` e `+0x10`. Não há verificação de nulidade (inferência: o chamador garante o objeto). |
| `param_2` | Repassado sem alteração | Tipo `undefined4` — pode ser ponteiro, `float` ou inteiro; o decompilador não soube inferir. |
| `param_3` | Repassado sem alteração | Idem `param_2`. |
| `param_4` | Coordenada/dimensão | Se `< 0`, é substituído por `*(int*)(this + 0xC)`. |
| `param_5` | Coordenada/dimensão | Se `< 0`, é substituído por `*(int*)(this + 0x10)`. |

> **Sentinela negativa:** o padrão "se o valor for negativo, use o campo do objeto" indica que valores negativos significam *"não especificado — use o padrão do objeto"*. Isso é comum em APIs de região/retângulo (`-1` = usar valor atual). (inferência)

---

## 3. Passo a passo

1. **Resolução de `param_4` (valor X / largura)**
   - `iVar4 = param_4;`
   - Se `param_4 < 0` → `iVar4 = *(int*)(param_1 + 0xC);`
   - Ou seja: usa o campo do objeto em `+0xC` como valor padrão.

2. **Resolução de `param_5` (valor Y / altura)**
   - `iVar3 = param_5;`
   - Se `param_5 < 0` → `iVar3 = *(int*)(param_1 + 0x10);`
   - Usa o campo do objeto em `+0x10` como valor padrão.

3. **Chamada principal**
   - `uVar1 = FUN_1002de03(DAT_100faaa8, param_2, param_3, iVar4, iVar3);`
   - O primeiro argumento é **um global** (`DAT_100faaa8`), não o `this`. Isso sugere que `FUN_1002de03` é um método de um *singleton*/gerenciador global, e `DAT_100faaa8` é o ponteiro para essa instância (ou um seletor/vtable). (inferência)
   - O retorno é 1 byte → interpretado como `bool`.

4. **Verificação de sucesso**
   - `cVar2 = FUN_1001fd54();`
   - Chamada **sem argumentos visíveis** na descompilação. Muito provavelmente lê um estado global/`EAX`/`flags` definido pela chamada anterior (ex.: "operação bem-sucedida?", "há resultado pendente?", "último erro?"). (inferência)
   - Se `cVar2 == 0` → caminho de falha.

5. **Caminho de falha — lançamento de exceção**
   - `param_4 = 0;`
   - `__CxxThrowException_8(&param_4, &DAT_100d5be0);`
   - A descompilação mostra o endereço de um slot de pilha que recebeu `0`. Na prática isso corresponde a `__CxxThrowException(nullptr, &type_info)` — ou seja, lança-se uma exceção **com ponteiro nulo** e tipo descrito por `DAT_100d5be0`. (inferência — o Ghidra modelou o `push 0` como endereço de variável local)
   - `DAT_100d5be0` é quase certamente um `std::type_info` (ou estrutura de descrição de exceção do runtime MSVC). (inferência)
   - A função **não retorna** nesse ramo (a ferramenta marca `Subroutine does not return`).

6. **Caminho de sucesso**
   - Retorna `uVar1` (o `bool` obtido em `FUN_1002de03`).

---

## 4. Globais e estruturas

### Offsets do objeto (`param_1` / `this`)

| Offset | Tamanho | Uso observado | Significado provável |
|---|---|---|---|
| `+0x0C` | 4 bytes | Lido quando `param_4 < 0` | Valor padrão A (ex.: X, largura, limite) (inferência) |
| `+0x10` | 4 bytes | Lido quando `param_5 < 0` | Valor padrão B (ex.: Y, altura, limite) (inferência) |

> Os offsets `+0x0C` e `+0x10` são consecutivos e do mesmo tamanho, sugerindo um **par** de campos (par de coordenadas ou par de dimensões). (inferência)

### Globais referenciados

| Símbolo | Papel observado | Significado provável |
|---|---|---|
| `DAT_100FAAA8` | 1º argumento de `FUN_1002de03` | Ponteiro para objeto/singleton global, ou seletor de método (inferência) |
| `DAT_100D5BE0` | 2º argumento de `__CxxThrowException_8` | `type_info` / descritor de tipo da exceção (inferência) |

---

## 5. Chamadas importantes

| Função | Argumentos | Retorno | Papel |
|---|---|---|---|
| `FUN_1002DE03` | `(DAT_100faaa8, p2, p3, iVar4, iVar3)` | `undefined1` (bool) | **Operação principal** — executa a consulta/verificação de fato |
| `FUN_1001FD54` | *(nenhum visível)* | `char` (bool) | **Verificação de estado/sucesso** após a operação (inferência) |
| `__CxxThrowException_8` | `(&slot_com_0, &DAT_100d5be0)` | — (noretorno) | Lança exceção C++ no caminho de falha |

---

## 6. Pseudocódigo limpo

```c
// ---------------------------------------------------------------------------
// FUN_10013BBE  (nome provável: ConsultaRegiao / TesteRegiao)
//
// bool this->Metodo(void* a, void* b, int x, int y)
//   - x < 0  =>  usa this->campo_0C
//   - y < 0  =>  usa this->campo_10
//   - delega a consulta ao objeto global DAT_100FAAA8
//   - se o estado de sucesso (FUN_1001FD54) for falso, lança exceção
// ---------------------------------------------------------------------------
bool FUN_10013BBE(void* this, undefined4 a, undefined4 b, int x, int y)
{
    // --- 1. Resolve valores padrão ---------------------------------------
    int valorA = (x < 0) ? *(int*)((char*)this + 0x0C) : x;
    int valorB = (y < 0) ? *(int*)((char*)this + 0x10) : y;

    // --- 2. Executa a consulta no objeto global --------------------------
    bool resultado = FUN_1002DE03(DAT_100FAAA8, a, b, valorA, valorB);

    // --- 3. Valida o estado da operação ----------------------------------
    if (!FUN_1001FD54()) {
        // Falha: lança exceção com ponteiro nulo e tipo DAT_100D5BE0
        __CxxThrowException_8(NULL, (void*)&DAT_100D5BE0);   // noreturn
    }

    // --- 4. Retorna o resultado ------------------------------------------
    return resultado;
}
```

---

## 7. Observações e limitações da análise

- **Sem verificação de `this == NULL`:** o objeto é dereferenciado diretamente em `+0xC`/`+0x10`. Se um desses offsets for alcançado, `this` precisa ser válido.
- **`param_2` e `param_3` são opacos:** tipados como `undefined4`; podem ser ponteiros, `float` empacotados ou inteiros. Não há operação sobre eles dentro desta função — apenas repasse.
- **`FUN_1001FD54` sem argumentos:** a descompilação não mostra parâmetros, mas a função pode estar lendo `EAX`/flags de status ou uma variável global. Vale inspecionar isoladamente para confirmar.
- **Exceção com ponteiro nulo:** o padrão `__CxxThrowException(0, &type_info)` é atípico em código C++ "normal" e pode indicar uma falha proposital/defensiva do runtime ou de um módulo de script (comum em builds Blitz3D/BBB3D). (inferência)
- **Natureza do `bool`:** o retorno de 1 byte é consistente com `bool` do MSVC, mas também poderia ser um byte de status. (inferência)
- **Nenhum offset além de `+0xC`/`+0x10` foi observado**; o layout completo do objeto em `param_1` permanece desconhecido.