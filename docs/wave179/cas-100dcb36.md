# Relatório de Análise: `FUN_100dcb36`

## 1. Informações Gerais
*   **Endereço:** `0x100dcb36`
*   **Convenção de Chamada:** Provavelmente `__cdecl` ou `__thiscall` (recebe `this` em `param_1`).
*   **Nome Provável:** `ProcessarLoopEntidade` / `ExecutarFrameEntidade` / `Entity_MainLoop` (inferência).
*   **Retorno:** `int` (Código de status/erro: `0` para sucesso/condição específica, negativo para erro/parada).

## 2. Parâmetros
| Nome (Original) | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` (provavelmente `Entity*` ou `Object*`) | Ponteiro para a estrutura da entidade/objeto principal (inferência: ponteiro `this`). |

## 3. Estruturas e Offsets Acessados (em `param_1`)
| Offset | Tipo | Descrição / Uso Contexto |
| :--- | :--- | :--- |
| `+0x58` | `int` | **Estado/Modo da Entidade** (comparado com `4`). |
| `+0x1d8` | `void*` / `struct*` | **Sub-objeto / Componente / Buffer** passado para `FUN_100f1425`. |

## 4. Chamadas Importantes (Callees)
| Endereço | Nome (Original) | Assinatura Inferida | Descrição |
| :--- | :--- | :--- | :--- |
| `0x100f1425` | `FUN_100f1425` | `int FUN_100f1425(void* componente, int arg2)` | Verifica condição no componente `+0x1d8`. Retorna `!= 0` para verdadeiro/sucesso. |
| `0x100dc41e` | `FUN_100dc41e` | `int FUN_100dc41e(int entidade, int a2, int a3, int a4)` | Função principal de processamento/atualização da entidade. Args: `0, 1, 0`. |

## 5. Análise Passo a Passo
1.  **Início do Loop:** Entra em um loop `do-while` infinito até que uma condição de quebra seja atendida.
2.  **Verificação de Estado Específico:** Verifica se o campo em `param_1 + 0x58` é igual a `4` (Estado "Ativo/Específico"?).
3.  **Verificação de Componente (Condicional):** Se o estado for `4`:
    *   Chama `FUN_100f1425(param_1 + 0x1d8, 0)`.
    *   Se a função retornar **diferente de zero (sucesso/verdadeiro)**, a função **retorna `0` imediatamente** (Sucesso/Finalização Limpa).
4.  **Processamento Principal:** Chama `FUN_100dc41e(param_1, 0, 1, 0)` para executar a lógica de frame/atualização da entidade. Armazena o retorno em `iVar1`.
5.  **Condição de Continuação do Loop:** O loop continua (`while`) se:
    *   `iVar1 >= 0` (Sucesso/Continuar), **OU**
    *   `iVar1 == -3` (Código específico de "Continuar/Aguardar"/"Não Pronto" - inferência).
6.  **Saída de Erro/Parada:** Se `iVar1` for negativo e diferente de `-3` (ex: `-1`, `-2`, `-4`, etc.), o loop quebra e a função **retorna o código de erro `iVar1`**.

## 6. Pseudocódigo Limpo (C-style)

```c
// Inferência: Entidade *ent
int ProcessarLoopEntidade(Entidade *ent)
{
    int status;

    do
    {
        // Verifica se a entidade está no estado '4' (ex: Estado "Jogando"/"Ativo")
        if (ent->estado == 4) // Offset +0x58
        {
            // Verifica condição no componente/sub-sistema no offset +0x1d8
            // FUN_100f1425 retorna != 0 para "Condição Satisfeita" ou "Sucesso"
            if (VerificarComponente(&ent->componente_0x1d8, 0) != 0) // FUN_100f1425
            {
                return 0; // Sucesso / Finalização solicitada limpa
            }
        }

        // Executa o processamento principal do frame/turno
        // Args: ent, 0, 1, 0 (flags/modos inferidos)
        status = AtualizarEntidadePrincipal(ent, 0, 1, 0); // FUN_100dc41e

        // Continua loop se:
        //  - status >= 0 (OK / Continuar)
        //  - status == -3 (Código especial: "Aguardar" / "Tentar Novamente" / "Não Bloqueante")
    } while (status >= 0 || status == -3);

    // Retorna código de erro/parada (ex: -1, -2, -4, etc.)
    return status;
}
```

## 7. Observações e Inferências
*   **Offset `+0x58 == 4`**: Indica um estado específico da máquina de estados da entidade (inferência).
*   **Offset `+0x1d8`**: Provavelmente um ponteiro para um sub-sistema (IA, Física, Animação, Rede) verificado apenas nesse estado.
*   **`FUN_100f1425`**: Parece uma verificação de "saída" ou "conclusão" para o estado 4. Se verdadeiro, encerra a função com sucesso (`0`).
*   **`FUN_100dc41e`**: O "Game Tick" da entidade. O tratamento de `-3` sugere um estado de *yield* ou *retry* não fatal.
*   **Retorno `0`**: Duplo significado: Sucesso na verificação do estado 4 OU propagação de sucesso de `FUN_100dc41e` (se o loop quebrar com `status == 0`, o que não acontece pois `>=0` continua). **Correção:** O loop *só* quebra se `status < 0` e `!= -3`. Portanto, `return 0` **só** ocorre via `FUN_100f1425`. Se `FUN_100dc41e` retorna `0`, o loop continua.