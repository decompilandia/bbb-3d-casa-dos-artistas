# Relatório de Análise: `FUN_1002cab6`

## 1. Assinatura e Convenção
| Item | Detalhe |
| :--- | :--- |
| **Nome Original** | `FUN_1002cab6` |
| **Convenção** | `__fastcall` (parâmetro `param_1` em `ECX`) |
| **Retorno** | `void` |
| **Nome Sugerido** | `Entity_ResetTimer` / `Timer_InitDuration` (inferência) |

## 2. Parâmetros
| Registrador/Stack | Nome | Tipo Provável | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` | `param_1` | `Entity*` / `TimerStruct*` | Ponteiro para a instância da entidade/estrutura de temporizador. |

## 3. Estrutura de Dados Inferida (`TimerStruct` / Entidade)
Offsets baseados em `param_1` (base `ECX`):

| Offset | Tipo | Tamanho | Nome Sugerido | Valor Escrito | Função Presumida |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `+0x04` | `uint8_t` / `bool` | 1 byte | `m_bTimerActive` / `m_Flags` | `0` | Flag de estado (desativado/zerado). |
| `+0x10` | `int32_t` | 4 bytes | `m_iDuration` / `m_TargetTime` | Resultado de `__ftol()` | Duração alvo ou timestamp final (em unidades inteiras, ex: ms ou ticks). |

> **Nota:** O código assume que um valor de ponto flutuante (`float`/`double`) já está no topo da pilha do coprocessador x87 (`ST(0)`) antes da chamada.

## 4. Análise Passo a Passo
1.  **Conversão Float-para-Int**: Chama `__ftol()` (rotina intrínseca do MSVC). Converte o valor em `ST(0)` (topo da pilha FPU) para `long` (32-bit signed int) truncando a parte fracionária. Resultado retornado em `EAX`.
2.  **Zerar Flag de Estado**: Escreve `0` (byte) no offset `+0x4` da estrutura. Indica reinicialização ou parada do temporizador.
3.  **Armazenar Duração**: Escreve o inteiro convertido (`EAX`) no offset `+0x10`. Define o valor alvo do temporizador.
4.  **Retorno**: `RETN`.

## 5. Chamadas Importantes / Intrínsecos
*   `__ftol`: Conversão padrão `float` -> `int` (truncamento). Necessário porque o Blitz3D/BlitzMax frequentemente passa valores numéricos (tempo, distância) em registradores FPU.

## 6. Pseudocódigo Limpo (C)

```c
// Estrutura inferida (layout parcial)
typedef struct TimerComponent {
    // +0x00: ... (outros campos, ex: vtable, ponteiros)
    uint8_t  m_Flags;          // +0x04
    // +0x05..+0x0F: padding / outros campos
    int32_t  m_TargetDuration; // +0x10 (ou m_TargetTick)
    // ...
} TimerComponent;

// ---------------------------------------------------------

void __fastcall Entity_ResetTimer(TimerComponent* this)
{
    // PRECONDITION: Valor float (duração/tempo) deve estar em ST(0) da FPU.
    
    // 1. Converte float (ST(0)) para int (truncamento)
    int32_t durationInt = (int32_t)__ftol(); // Intrínseco: pop ST(0) -> EAX
    
    // 2. Reseta flag de controle (ex: "ativo", "pausado", "looping")
    this->m_Flags = 0; 
    
    // 3. Define a duração alvo / timestamp final
    this->m_TargetDuration = durationInt;
}
```

## 7. Contexto de Uso Provável (Inferência)
*   Chamado antes de iniciar uma contagem regressiva ou progressiva.
*   O `float` na FPU provavelmente vem de uma chamada anterior a uma função Blitz3D como `MilliSecs()`, `GetTimer()`, ou um literal de script convertido para float.
*   O `m_Flags = 0` sugere que a estrutura é reutilizada (pool de entidades) ou que o timer é explicitamente parado/zerado antes de receber novo valor.