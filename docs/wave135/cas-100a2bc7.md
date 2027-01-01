# Relatório de tradução — `__startOneArgErrorHandling`

## 1. Identificação

| Item | Valor |
|---|---|
| Nome atribuído | `__startOneArgErrorHandling` |
| Origem do nome | Assinatura FLIRT **"Visual Studio"** (runtime/CRT MSVC), *Single Match* |
| Convenção de chamada | `__fastcall` |
| Arquitetura provável | **x86 32 bits** (Blitz3D gera binários 32 bits) — *(inferência)* |
| Tipo de retorno | `float10` (10 bytes, devolvido em **ST(0)** do x87) — típico de `long double` no MSVC x86 |

> ⚠️ **Ressalva importante:** o nome vem de *match* de biblioteca, não de símbolo real do binário. O corpo da função (wrapper em torno de valor x87 + uma única chamada interna) **não corresponde ao padrão esperado de código CRT** de tratamento de erros. Trate o nome como *palpite de Ghidra* e a semântica real como não confirmada. *(inferência)*

---

## 2. Parâmetros

Assumindo `__fastcall` x86 (ECX/EDX em registrador, resto na pilha):

| Parâmetro | Tipo Ghidra | Localização provável | Uso no corpo |
|---|---|---|---|
| `param_1` | `undefined4` | ECX | **não usado** |
| `param_2` | `undefined4` | EDX | 1º argumento de `FUN_100a87d5` |
| `param_3` | `undefined2` | `[esp+4]` | **apenas o endereço** é usado (`&param_3`) |
| `param_4` | `undefined4` | `[esp+8]` | **não usado** |
| `param_5` | `undefined4` | `[esp+12]` | copiado para `local_1c` |
| `param_6` | `undefined4` | `[esp+16]` | copiado para `local_18` |

**Sinais de que o protótipo é pouco confiável:**
- `param_3` declarado como `undefined2` (WORD) é atípico para argumento de pilha.
- Dois parâmetros (`param_1`, `param_4`) são completamente ignorados.
- `&param_3` (tomar o endereço de um argumento de pilha) indica que o Ghidra possivelmente **errou o layout da pilha** ou que a função é um *thunk* que repassa um bloco de argumentos.

*(inferência)*

---

## 3. Frame local (offsets gerados pelo Ghidra)

Os nomes `local_XX` são **offsets hexadecimais de frame inventados pelo Ghidra**, não nomes reais.

| Nome | Tamanho | Observação |
|---|---|---|
| `local_24` | 8 bytes (`undefined1[8]`) | buffer inicial; **passado por ponteiro** para `FUN_100a87d5` |
| `local_1c` | 4 bytes | recebe `param_5` |
| `local_18` | 4 bytes | recebe `param_6` |
| *(gap 0x14–0x0C)* | 8 bytes | não nomeado pelo Ghidra — possivelmente registradores salvos/padding *(inferência)* |
| `local_c` | 8 bytes (`double`) | guarda ST(0) de entrada |

**Observação estrutural:** `local_24[8]` + `local_1c` + `local_18` são **contíguos** e somam **16 bytes**. Isso sugere um pequeno registro/struct montado na pilha e entregue por ponteiro a `FUN_100a87d5`. *(inferência)*

**Nenhum global é referenciado diretamente** nesta função.

---

## 4. Passo a passo

1. **Captura ST(0):** lê o valor de ponto flutuante que está no topo da pilha x87 na entrada e o grava em `local_c`. O Ghidra modela isso como `double` (8 bytes), truncando o `float10` real de 10 bytes. *(inferência)*
2. **Copia `param_5`** (4 bytes) para `local_1c`.
3. **Copia `param_6`** (4 bytes) para `local_18`.
4. **Chama `FUN_100a87d5`** com três argumentos:
   - `param_2` (valor simples, provavelmente ponteiro ou inteiro);
   - `local_24` → endereço do buffer de 16 bytes montado nos passos 2–3;
   - `&param_3` → endereço do argumento de pilha.
5. **Retorna o valor salvo em `local_c`** convertido de volta para `float10`.

> **Conclusão operacional:** em relação ao valor x87, a função é um ***pass-through*** — devolve exatamente o ST(0) que recebeu, preservando-o através da chamada interna. O efeito real está todo em `FUN_100a87d5`. *(inferência)*

---

## 5. Chamadas importantes

| Alvo | Assinatura observada | Comentário |
|---|---|---|
| `FUN_100a87d5` | `(uint a2, void* buf16, void* p_a3)` | **Não nomeada.** É o único callee. Recebe um buffer de 16 bytes construído localmente. Pelos indícios (registro de estado + ponteiro para argumentos), candidatos plausíveis: helper de **registro/entrada de escopo de exceção (SEH)**, *save/restore* de contexto, ou *trampoline* de despacho. **Nenhum confirmado.** *(inferência)* |

---

## 6. Artefatos do descompilador (atenção)

- **`in_ST0`** não é um parâmetro real: é o Ghidra representando a pilha x87, que ele não modela bem. O valor provavelmente vem de um `fld` logo no prólogo, ou é o valor de retorno já posicionado em ST(0) por convenção da ABI MSVC x86. *(inferência)*
- **`local_c` como `double`** é um *downcast* forçado; o tipo correto seria `float10`/`long double`. *(inferência)*
- O retorno `(float10)local_c` implica um `fstp`/`fld` no fim — ou seja, o compilador fez *spill* e *reload* do valor x87. *(inferência)*

---

## 7. Pseudocódigo limpo

```c
/* ---------------------------------------------------------------------------
 * __startOneArgErrorHandling
 *
 * Origem do nome : assinatura FLIRT "Visual Studio" (CRT MSVC) - NAO CONFIRMADA
 * Convenção      : __fastcall (x86 32 bits)
 * Retorno        : float10 em ST(0)
 * Papel aparente : wrapper que preserva o valor x87 de entrada e delega
 *                  todo o trabalho a FUN_100a87d5.            (inferência)
 * ------------------------------------------------------------------------ */

float10 __startOneArgErrorHandling(
    uint    a1,   /* ECX      - NAO usado no corpo                          */
    uint    a2,   /* EDX      - 1o arg de FUN_100a87d5                      */
    ushort  a3,   /* [esp+4]  - somente o ENDERECO e usado                  */
    uint    a4,   /* [esp+8]  - NAO usado                                   */
    uint    a5,   /* [esp+12] - vai para campo1                             */
    uint    a6)   /* [esp+16] - vai para campo2                             */
{
    float10 st0_entrada;   /* valor x87 presente em ST(0) na entrada        */
    byte    buf[8];        /* local_24                                      */
    uint    campo1;        /* local_1c  <- a5                               */
    uint    campo2;        /* local_18  <- a6                               */

    /* 1. Preserva ST(0) atravessando a chamada (Ghidra trunca p/ 8 bytes) */
    st0_entrada = ST0;

    /* 2-3. Monta um registro de 16 bytes contiguos: buf[8] + campo1 + campo2 */
    campo1 = a5;
    campo2 = a6;

    /* 4. Delega ao helper nao nomeado */
    FUN_100a87d5(a2, /*byte*/ buf, /*void*/ &a3);

    /* 5. Devolve o mesmo valor x87 recebido (pass-through) */
    return st0_entrada;
}
```

---

## 8. Resumo em uma linha

Wrapper `__fastcall` de 32 bits que **salva ST(0)**, monta um registro local de 16 bytes a partir de `param_5`/`param_6`, chama `FUN_100a87d5(param_2, &registro, &param_3)` e **devolve o ST(0) original inalterado**; o nome `__startOneArgErrorHandling` é um palpite de FLIRT e a semântica de "tratamento de erros" permanece **não confirmada**. *(inferência)*