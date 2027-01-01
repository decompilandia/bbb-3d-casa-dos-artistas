## Relatório de Análise: `FUN_1009aef3`

### 1. Identificação
*   **Endereço:** `0x1009AEF3`
*   **Nome Provável:** `ProcessarEventoCondicional` / `ExecutarSeFlagAtiva` (inferência)
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__stdcall` (comum em Blitz3D/BBB3D), acessando parâmetros via `EBP` (stack frame).
*   **Tipo de Retorno:** `void`

---

### 2. Parâmetros e Variáveis Locais (Offsets relativos a `EBP`)
*Observação: A função não possui prólogo padrão visível no snippet (ex: `push ebp; mov ebp, esp`), mas acessa `unaff_EBP`. Os offsets abaixo são baseados no uso observado.*

| Offset | Tipo (inferido) | Nome Sugerido | Descrição / Uso |
| :--- | :--- | :--- | :--- |
| `+8` | `void*` / `int` | `param1` / `arg_0` | 1º argumento da função chamadora. Passado para `FUN_1009ae2b`. |
| `+0xC` (12) | `void*` / `int` | `param2` / `arg_1` | 2º argumento da função chamadora. Passado para `FUN_1009ae2b`. |
| `-0x1C` (-28) | `int` | `local_flag_ou_id` | Variável local (provavelmente flag de estado ou ID de entidade). Passado como 3º arg para `FUN_1009ae2b`. |
| `+0x18` (24) | `void*` / `int` | `param4` / `arg_3` | 4º argumento da função chamadora (offset positivo alto sugere muitos args ou frame grande). Passado para `FUN_1009ae2b`. |
| `-0x20` (-32) | `int` | `condicao_execucao` | **Variável de controle principal.** Testada contra `0` (false/NULL). Se zero, executa a chamada. |

---

### 3. Análise Passo a Passo

1.  **Verificação da Condição (Guarda):**
    *   Lê o inteiro em `[EBP - 0x20]` (`condicao_execucao`).
    *   **Se valor != 0:** A função retorna imediatamente sem fazer nada (early exit).
    *   **Se valor == 0:** Prossegue para o bloco de execução.

2.  **Chamada de Sub-rotina (`FUN_1009ae2b`):**
    *   Prepara 4 argumentos na pilha (ordem inversa para `cdecl`):
        1.  `[EBP + 0x18]` (`param4`)
        2.  `[EBP - 0x1C]` (`local_flag_ou_id`)
        3.  `[EBP + 0xC]` (`param2`)
        4.  `[EBP + 8]` (`param1`)
    *   Chama `FUN_1009ae2b` (endereço `0x1009AE2B`).
    *   *Nota:* `FUN_1009ae2b` está logo acima no endereçamento (offset -0xC8), sugerindo ser uma rotina auxiliar interna ("helper").

3.  **Retorno:**
    *   Retorna ao chamador (`retn`).

---

### 4. Globais, Estruturas e Chamadas Importantes

#### Chamada Principal: `FUN_1009ae2b` (0x1009AE2B)
*   **Assinatura Inferida:** `void FUN_1009ae2b(int arg1, int arg2, int arg3, int arg4);`
*   **Contexto:** Rotina de processamento de lógica de jogo, renderização, ou manipulação de entidade/interface. Como recebe 4 parâmetros variados (argumentos da função pai + uma local), provavelmente executa uma ação complexa (ex: spawnar entidade, tocar som, mudar cena, atualizar UI).

#### Estruturas de Dados (Inferência)
*   O uso de `EBP + 0x18` (24 bytes acima do frame base) para um argumento sugere que a **função chamadora (pai) possui uma pilha de argumentos grande** (pelo menos 6 argumentos de 4 bytes = 24 bytes) ou uma estrutura grande passada por valor/referência.
*   `local_flag_ou_id` (`EBP - 0x1C`) é uma variável de pilha da função *pai* (ou desta, se o frame for compartilhado/otimizado), usada para passar estado local para o helper.

---

### 5. Pseudocódigo Limpo (Estilo C)

```c
// Endereço: 0x1009AEF3
// Inferência: Função wrapper condicional que delega execução para helper se flag for falsa/zero.

void ProcessarEventoCondicional(void)
{
    // 'condicao_execucao' está em [EBP - 0x20] (variável local da função pai ou desta)
    // Se a condição for VERDADEIRA (non-zero), NÃO executa a ação (Guarda Invertida).
    if (condicao_execucao != 0) 
    {
        return; 
    }

    // Prepara argumentos para o helper FUN_1009ae2b
    // arg1: Primeiro parâmetro da função pai (EBP + 8)
    // arg2: Segundo parâmetro da função pai (EBP + 0xC)
    // arg3: Variável local da função pai/esta (EBP - 0x1C) - ex: ID do objeto, flag local
    // arg4: Quarto parâmetro da função pai (EBP + 0x18) - offset alto indica muitos args na pai
    
    ExecutarLogicaHelper( 
        param1_pai,           // [EBP + 8]
        param2_pai,           // [EBP + 0xC]
        local_flag_ou_id,     // [EBP - 0x1C]
        param4_pai            // [EBP + 0x18]
    );
    
    // FUN_1009ae2b não parece ter retorno usado (void)
    return;
}

// Helper chamado (Definição inferida em 0x1009AE2B)
void ExecutarLogicaHelper(int contexto1, int contexto2, int id_ou_flag, int contexto4);
```

---

### 6. Observações Finais e Inferências Críticas

1.  **Lógica Invertida (Inferência Forte):** O teste `if (var == 0) { call }` implica que a variável em `-0x20` atua como uma **flag de inibição** ("já executado", "bloqueado", "pulado"). Se *setada* (non-zero), a ação é suprimida.
2.  **Frame Pointer Compartilhado / Otimização (Inferência):** A função acessa `EBP + 8`, `EBP + 0xC`, `EBP + 0x18` (argumentos do *chamador*) e `EBP - 0x1C`, `EBP - 0x20` (locais do *chamador* ou seus próprios). Isso sugere fortemente que **esta função não possui prólogo/epílogo próprio** (`push ebp / mov ebp, esp`) e foi inlinada ou compilada como "naked" / tail-call helper dentro do frame da função pai. O Ghidra a detectou como função separada por ter um label/entry point, mas ela opera no stack frame da função anterior.
3.  **Origem Blitz3D/BBB3D:** Padrão típico de scripts de eventos compilados: "Se variável X for 0, execute ação Y com parâmetros atuais".
4.  **Offset `+0x18`:** Indica que a função pai recebe **no mínimo 6 parâmetros** (6 * 4 = 24 = 0x18) ou tem uma estrutura grande alocada na pilha antes dos args.