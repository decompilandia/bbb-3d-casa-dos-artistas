# Relatório de análise — `FUN_1007EAF5`

## 1. Identificação

| Campo | Valor |
|---|---|
| Endereço | `0x1007EAF5` |
| Nome no binário | `FUN_1007eaf5` (sem símbolo — nome gerado pelo Ghidra) |
| Tipo de retorno | `float10` (x87 de 80 bits / `long double`), devolvido em `ST(0)` |
| Cluster de código | `0x1007EAF5` – `0x1007F3xx` (módulo vizinho: `1007EC32`, `1007EEE5`, `1007F0FC`, `1007F184`, `1007F1D1`, `1007F385`) |
| Confiança global | **Baixa/média** — assinatura provavelmente distorcida pelo decompilador |

### Nome provável (inferência)

> **`AvaliarValorFloatSeguro`** / `EvalFloatSafe` — *avaliador de valor numérico com caminho de fallback* **(inferência)**

Justificativa: a função (a) pré-valida um argumento numérico, (b) resolve um alvo interno, (c) tenta um cálculo que devolve ponto flutuante e (d) em caso de falha devolve **o próprio valor de entrada** convertido para 80 bits. Esse padrão "tenta calcular, senão devolve a entrada" é típico de *getters/avaliadores* de propriedade ou de comandos numéricos do runtime.

Alternativas plausíveis **(inferência)**: `ObterPropriedadeFloat`, `ResolverValorComando`, `ClampEExecuta`.

---

## 2. Assinatura e parâmetros

A assinatura original do Ghidra é **suspeita**: mistura `undefined4`, `undefined8` e `double`, e ainda toma o endereço de `param_4`. Em código x86 com argumentos de ponto flutuante passados **pela pilha**, o decompilador costuma errar o particionamento.

| Parâmetro | Tipo Ghidra | Leitura provável | Observações |
|---|---|---|---|
| `param_1` | `undefined4` | `void* ctx` / handle do objeto **(inferência)** | Repassado a `FUN_1007EEE5` e `FUN_1007F1D1` — atua como "objeto de origem" |
| `param_2` | `undefined4` | inteiro/flag ou ponteiro de 32 bits | Passado adiante sem alteração |
| `param_3` | `undefined8` | **possivelmente dois `u32`** ou um ponteiro de 64 bits | Passado adiante sem alteração; não há evidência de dereferência aqui |
| `param_4` | `double` | valor numérico de entrada | **É o único argumento cujo endereço é tomado** → candidato a *out-parameter* |
| `param_5` | `undefined4` | inteiro/flag | Repassado a `FUN_1007EEE5` e `FUN_1007F0FC` |

> **Observação importante (inferência):** `&param_4` é entregue a `FUN_1007EEE5`. Isso sugere que essa função **pode escrever de volta** em `param_4` (normalização, clamp, conversão de unidade). Se confirmado, o `return (float10)param_4` do caminho alternativo devolve o valor **já possivelmente modificado**, e não o original.

---

## 3. Passo a passo

1. **Pré-validação / preparação do argumento numérico**
   `iVar1 = FUN_1007EEE5(param_1, &param_4, param_5)`
   Recebe o contexto, o endereço do valor e o último argumento. Retorna um valor usado como booleano.

2. **Tratamento de falha da validação (não-fatal)**
   `if (iVar1 == 0) FUN_1007EC32();`
   Como **não há `return`** após a chamada, `FUN_1007EC32` é um handler que **não interrompe a execução**: tipicamente log/aviso, assert não-fatal, ou aplicação de valor padrão **(inferência)**.

3. **Resolução do alvo interno**
   `iVar1 = FUN_1007F1D1(param_1)`
   Deriva um ponteiro/handle a partir de `param_1`. É usado tanto como 1º argumento de `FUN_1007F0FC` quanto como argumento de `FUN_1007F184` — ou seja, é um **recurso que precisa ser liberado** no caminho de saída **(inferência)**.

4. **Teste composto do caminho rápido**
   `if ((DAT_100E8530 == 0) && (iVar1 != 0))`
   Exige **duas** condições: a global desligada **e** o alvo válido.

5. **Caminho rápido — cálculo principal**
   `fVar2 = FUN_1007F0FC(iVar1, param_2, param_3, 0, param_4, param_5)`
   Note o **argumento extra literal `0`** na 4ª posição (a função destino recebe 6 argumentos, esta recebe 5). Esse zero é provavelmente um campo de *flags/modo/máscara* fixado em 0 **(inferência)**.
   Retorna imediatamente o `float10` calculado.

6. **Caminho alternativo — desfação e fallback**
   `FUN_1007F184(iVar1);` → libera/desfaz o recurso obtido no passo 3.
   `FUN_1007F385();` → chamada sem argumentos visíveis; provavelmente finaliza estado global ou recebe argumentos perdidos pelo decompilador **(inferência)**.
   `return (float10)param_4;` → converte o valor de entrada (double) para 80 bits e devolve.

### Assimetria relevante
No **caminho rápido** `FUN_1007F184` **não** é chamada. Duas leituras possíveis **(inferência)**:
- `FUN_1007F0FC` consome/libera o recurso internamente (transferência de propriedade); ou
- `FUN_1007F184` não é um "free", mas sim um *rollback*/cancelamento, chamado apenas quando o cálculo foi abortado.

---

## 4. Globais e estruturas

### Globais identificados

| Símbolo | Endereço | Tamanho | Uso observado | Hipótese |
|---|---|---|---|---|
| `DAT_100E8530` | `0x100E8530` | não determinado | Testado contra `0`; quando **diferente de zero**, força o caminho alternativo | Flag de estado global: "desligado/ocupado/encerrando/depuração" **(inferência)** |

### Estruturas e offsets

> **Nenhum offset de campo foi resolvido nesta função.** O Ghidra não materializou nenhum acesso `*(tipo *)(reg + offset)` — todos os dados trafegam como valores opacos (`undefined4` / `undefined8`) repassados entre funções. Qualquer tabela de offsets aqui seria inventada.

O que se pode afirmar com segurança:
- `param_1` **não é dereferenciado** dentro de `FUN_1007EAF5`; ele é apenas repassado. O layout do objeto só será visível ao analisar `FUN_1007EEE5`, `FUN_1007F1D1` e `FUN_1007F0FC`.
- `param_3` (`undefined8`) também **não é dereferenciado** aqui — pode ser par de inteiros, ponteiro ou valor de ponto flutuante duplo.

---

## 5. Chamadas importantes

| Endereço | Arg(s) visíveis | Retorno usado? | Papel provável **(inferência)** |
|---|---|---|---|
| `FUN_1007EEE5` | `param_1`, `&param_4`, `param_5` | **Sim** (booleano) | Validar / normalizar / preparar o argumento numérico; possivelmente escreve em `param_4` |
| `FUN_1007EC32` | *(nenhum visível)* | Não | Handler de erro/aviso **não-fatal** ou aplicação de padrão |
| `FUN_1007F1D1` | `param_1` | **Sim** (handle/alvo) | Resolver alvo, componente ou recurso a partir do contexto |
| `FUN_1007F0FC` | `iVar1`, `param_2`, `param_3`, `0`, `param_4`, `param_5` | **Sim** (`float10`) | **Núcleo do cálculo** — devolve o valor numérico final |
| `FUN_1007F184` | `iVar1` | Não | Liberar / desfazer / cancelar o recurso do passo 3 |
| `FUN_1007F385` | *(nenhum visível)* | Não | Finalizar estado global ou "encerrar operação" |

---

## 6. Pontos em aberto (para análise futura)

1. **Convenção de chamada real** — o retorno `float10` implica `ST(0)`; confirmar se `param_1` é `this` (thiscall) ou primeiro argumento de pilha.
2. **`FUN_1007EEE5` como out-parameter** — verificar se ele grava em `&param_4`. Isso muda a semântica do fallback.
3. **Significado de `DAT_100E8530`** — localizar todas as escritas nesse endereço para deduzir a flag.
4. **Propriedade do recurso de `FUN_1007F1D1`** — confirmar em `FUN_1007F0FC` se há liberação interna (evita vazamento ou confirma transferência de posse).
5. **O literal `0`** em `FUN_1007F0FC` — identificar o parâmetro correspondente na função destino.
6. **`param_3`** — determinar se é par de `u32`, ponteiro ou `double`.

---

## 7. Pseudocódigo limpo

```c
/*
 * 0x1007EAF5 — Avaliador de valor numérico (float80) com fallback   [inferência]
 *
 * ctx   : objeto/handle de origem
 * argA  : argumento inteiro/flag
 * argB  : argumento largo (u64 ou par de u32)
 * valor : valor numérico de entrada (double) — endereço tomado, possível out-param
 * argE  : argumento inteiro/flag
 *
 * Retorna float de 80 bits (x87, ST(0)).
 */
float80 FUN_1007eaf5(void *ctx, uint argA, uint64 argB, double valor, uint argE)
{
    void *alvo;

    /* 1) Pré-validação / normalização do argumento numérico.
     *    Atenção: recebe o ENDEREÇO de 'valor' -> pode alterá-lo in-place. */
    if (FUN_1007eee5(ctx, &valor, argE) == 0)
        FUN_1007ec32();          /* handler não-fatal: log/aviso/padrão */

    /* 2) Resolve o alvo/recurso interno a partir do contexto. */
    alvo = FUN_1007f1d1(ctx);

    /* 3) Caminho rápido: flag global desligada E alvo válido. */
    if ((DAT_100e8530 == 0) && (alvo != 0))
        return FUN_1007f0fc(alvo, argA, argB, 0, valor, argE);
        /*      ^^^ 4º argumento é constante 0 (flags/modo?) */

    /* 4) Caminho alternativo: desfaz o recurso e devolve a entrada. */
    FUN_1007f184(alvo);
    FUN_1007f385();
    return (float80)valor;
}
```

### Resumo executivo

Função **curta e linear**, sem laços nem recursão. Atua como um *wrapper*: valida a entrada, resolve um recurso, e **ou** delega o cálculo a `FUN_1007F0FC` **ou** devolve o valor de entrada inalterado após desfazer o recurso. O comportamento é governado por uma única flag global (`DAT_100E8530`) e pela validade do recurso resolvido. Todos os nomes propostos acima são **inferências** derivadas do fluxo de dados; nenhum símbolo original foi recuperado do binário.