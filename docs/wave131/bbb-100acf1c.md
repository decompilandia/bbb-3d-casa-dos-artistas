# Relatório de Análise — `FUN_100acf1c`

## 1. Identificação

| Campo | Valor |
|---|---|
| Endereço | `0x100ACF1C` |
| Nome atual (Ghidra) | `FUN_100acf1c` |
| Nome provável | `Shutdown_RecursosDeRede` / `FecharConexao` (inferência) |
| Convenção | `__fastcall` (param em `ecx`/registrador, conforme ABI do decompilador) |
| Retorno | `int` — sempre `1` |

**Natureza da função:** rotina de **desligamento / liberação de recursos globais**. Ela não cria nada: apenas (a) opcionalmente notifica um objeto sobre o encerramento e (b) destrói/zera três ponteiros globais. O retorno constante `1` sugere um "sucesso sempre garantido" (inferência — típico de handlers de evento `onShutdown`/`onQuit`).

---

## 2. Assinatura

```c
int FUN_100acf1c(int param_1);
```

| Parâmetro | Tipo | Descrição |
|---|---|---|
| `param_1` | `int` (32 bits) | Valor/código passado adiante ao método de vtable `+0x10`. **Atenção:** só é utilizado se o bit `0x04` de `DAT_1011e794` estiver ligado; caso contrário o parâmetro é completamente ignorado (código morto). |

---

## 3. Globais e estruturas envolvidas

### 3.1 Variáveis globais

| Símbolo | Tipo | Papel provável |
|---|---|---|
| `DAT_1011e394` | `int*` | Ponteiro para o **objeto/interface principal** (conexão, socket ou gerenciador). Alvo de liberação no bloco 2. (inferência) |
| `DAT_1011e798` | `int*` | Ponteiro para um **segundo objeto/interface** auxiliar. Alvo de liberação no bloco 3. (inferência) |
| `DAT_1011e390` | `int` | Ponteiro para **bloco alocado no heap** (buffer/lista). Liberado via `FUN_1008ac27`. (inferência) |
| `DAT_1011e794` | `byte`/`dword` | **Campo de flags/estado**. Somente o bit `0x04` é testado aqui. (inferência) |
| `DAT_100d3920` | `byte[2]` | **Dado estático de 2 bytes** na seção de código/constantes — provavelmente um comando, opcode ou identificador de mensagem. (inferência) |

### 3.2 Layout de vtable (objeto em `DAT_1011e394`)

O padrão `(**(code **)(*PTR + N))(**PTR...)` indica objeto C com **ponteiro de vtable no offset 0**.

| Offset | Slot | Uso observado nesta função |
|---|---|---|
| `+0x00` | — | Carrega o próprio ponteiro da vtable |
| `+0x08` | método #2 | **Destrutor / `Release` / `Destroy`** — chamado com apenas `this`, seguido de `= NULL` (inferência) |
| `+0x10` | método #3 | **Envio / notificação / escrita** — 7 argumentos (inferência) |

> O mesmo slot `+0x08` é usado em `DAT_1011e798`, o que reforça que ambos os objetos compartilham (ou herdam) a mesma interface/vtable. (inferência)

### 3.3 Constante mágica

`0xFFFFD8F0` = **`-10000`** em `int32` com sinal. Valor "redondo", típico de **código de erro/motivo de encerramento** ou de um identificador reservado. (inferência)

---

## 4. Passo a passo

### Bloco 0 — Preparação do payload
```
local_8 = param_1;
```
Copia o parâmetro para uma variável local na pilha (slot de 4 bytes). Esse slot será passado **por endereço** adiante.

### Bloco 1 — Notificação condicional
```
if ((DAT_1011e794 & 4) != 0) {
    local_8 = 0xFFFFD8F0;                       // -10000
    obj->vtable[3](obj, &DAT_100d3920, 2, 0, 0, &local_8, 4);
}
```
- Testa o bit `0x04` do campo de flags `DAT_1011e794`.
- Se ligado, **sobrescreve** o payload com `-10000` (descartando `param_1`).
- Invoca o método de vtable `+0x10` do objeto `DAT_1011e394` com a seguinte lista de argumentos:

| # | Argumento | Observação |
|---|---|---|
| 1 | `DAT_1011e394` | `this` |
| 2 | `&DAT_100d3920` | buffer estático de 2 bytes |
| 3 | `2` | tamanho do buffer acima |
| 4 | `0` | não usado aqui |
| 5 | `0` | não usado aqui |
| 6 | `&local_8` | saída/payload de 4 bytes |
| 7 | `4` | tamanho do payload |

> ⚠️ **Observação de robustez:** este bloco **não verifica** se `DAT_1011e394 != NULL` antes de dereferenciar. O código assume que a flag `0x04` implica que o objeto é válido. Se essa invariantes for quebrada, há risco de acesso inválido. (inferência)

### Bloco 2 — Destruição do objeto principal
```
if (DAT_1011e394 != NULL) {
    obj->vtable[2](obj);      // Release / Destroy
    DAT_1011e394 = NULL;
}
```
Liberação clássica com **verificação de nulidade + nullificação pós-free** (evita dangling pointer / double-free).

### Bloco 3 — Destruição do objeto auxiliar
```
if (DAT_1011e798 != NULL) {
    obj->vtable[2](obj);
    DAT_1011e798 = NULL;
}
```
Idêntico ao bloco anterior, para o segundo objeto.

### Bloco 4 — Liberação do bloco heap
```
if (DAT_1011e390 != 0) {
    FUN_1008ac27(DAT_1011e390);   // free / delete
}
DAT_1011e390 = 0;
```
`FUN_1008ac27` é o **destruidor/free genérico** do módulo (inferência — recebe apenas o ponteiro, sem tamanho). Note que a atribuição `= 0` é feita **fora** do `if`, mas é inofensiva (já era zero).

### Bloco 5 — Retorno
```
return 1;
```

---

## 5. Chamadas importantes

| Alvo | Tipo | Papel |
|---|---|---|
| `[vtable+0x10]` de `DAT_1011e394` | método virtual | Envio/notificação de mensagem de encerramento (inferência) |
| `[vtable+0x08]` de `DAT_1011e394` | método virtual | Destruição / decremento de refcount (inferência) |
| `[vtable+0x08]` de `DAT_1011e798` | método virtual | Idem, objeto auxiliar |
| `FUN_1008ac27` | função externa | Libertação de memória heap (inferência) |

---

## 6. Inferências e ressalvas

- **(inferência)** O contexto "Blitz3D / Casa dos Artistas" sugere que `DAT_1011e394` seja um **objeto de rede/conexão com o servidor** e que a mensagem enviada carregue um código de motivo de desconexão.
- **(inferência)** A flag `0x04` em `DAT_1011e794` pode indicar "modo de erro/forçado", fazendo com que o código real seja substituído por `-10000`.
- **(inferência)** Os argumentos `0, 0` (posições 4 e 5) do método `+0x10` podem ser `flags` e `handle/reservado`.
- **Não inventado:** os offsets de membros internos dos objetos não são visíveis nesta função — apenas os slots de vtable `+0x08` e `+0x10` são observáveis.
- A ordem de liberação (objeto A → objeto B → heap) pode ser intencional (dependências) ou apenas arbitrária. (inferência)

---

## 7. Pseudocódigo limpo

```c
// 0x100ACF1C — Shutdown / liberação de recursos globais (inferência)
// param_1: código/motivo (usado apenas se o bit 0x04 de g_flags estiver setado)
// Retorna sempre 1.

int FUN_100acf1c(int param_1)
{
    int payload = param_1;

    // --- Bloco 1: notifica o objeto principal, se a flag 0x04 estiver ativa ---
    if (g_flags & 0x04) {                       // DAT_1011e794
        payload = -10000;                       // 0xFFFFD8F0 — código de encerramento (inferência)

        // vtable[3]: envio/notificação (inferência)
        g_objPrincipal->vtbl[3](
            g_objPrincipal,                     // this
            &g_msgEstatica,                     // DAT_100d3920
            2,                                  // tamanho do buffer estático
            0,
            0,
            &payload,                           // saída / payload de 4 bytes
            4                                   // tamanho do payload
        );
        // Nota: sem checagem de NULL — assume-se que a flag implica objeto válido.
    }

    // --- Bloco 2: destrói o objeto principal ---
    if (g_objPrincipal != NULL) {               // DAT_1011e394
        g_objPrincipal->vtbl[2](g_objPrincipal);   // Release / Destroy (inferência)
        g_objPrincipal = NULL;
    }

    // --- Bloco 3: destrói o objeto auxiliar ---
    if (g_objAuxiliar != NULL) {                // DAT_1011e798
        g_objAuxiliar->vtbl[2](g_objAuxiliar);
        g_objAuxiliar = NULL;
    }

    // --- Bloco 4: libera o bloco heap ---
    if (g_pBuffer != 0) {                       // DAT_1011e390
        FUN_1008ac27(g_pBuffer);                // free / delete (inferência)
    }
    g_pBuffer = 0;

    return 1;
}
```

### Tabela de renomeações sugeridas

| Nome original | Nome sugerido |
|---|---|
| `FUN_100acf1c` | `Shutdown_RecursosDeRede` |
| `DAT_1011e394` | `g_objPrincipal` |
| `DAT_1011e798` | `g_objAuxiliar` |
| `DAT_1011e390` | `g_pBuffer` |
| `DAT_1011e794` | `g_flags` |
| `DAT_100d3920` | `g_msgEstatica` |
| `FUN_1008ac27` | `LiberarMemoria` |