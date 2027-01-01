# Relatório de Análise: `FUN_10013aae`

## 1. Nome Provável
`ProcessarEntidadePrincipal` ou `AtualizarJogadorLocal` (inferência)
*Razão:* A função verifica se a entidade passada (`param_1`) é igual a um ponteiro global (`DAT_100faa80`), sugerindo tratamento especial para o "jogador local" ou "entidade principal da cena".

## 2. Parâmetros
| Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `param_1` | `int` (provavelmente `Entity*` ou `TEntity*`) | Ponteiro para a estrutura da entidade a ser processada. |

## 3. Passo a Passo
1.  **Pré-processamento Comum:** Chama `FUN_100138db(param_1)` para executar lógica padrão de atualização/processamento na entidade.
2.  **Verificação de Entidade Especial:** Compara `param_1` com o global `DAT_100faa80`.
3.  **Lógica Exclusiva (Se for a entidade principal):**
    *   Chama `FUN_10026b5f()` (provavelmente obtém estado de input, câmera ou tempo).
    *   Passa o resultado para `FUN_100138bb(uVar1)` (provavelmente aplica input/movimento à entidade principal).
4.  **Pós-processamento Comum:** Chama `FUN_1002749b(param_1)` para finalização (renderização, física, ou limpeza de frame).

## 4. Globais e Estruturas (Offsets)
| Endereço | Nome / Tipo | Descrição / Uso |
| :--- | :--- | :--- |
| `DAT_100faa80` | `g_pEntidadePrincipal` (inferência) | Ponteiro global (`int`/`Entity*`) para a entidade controlada pelo jogador ou câmera ativa. Comparado com `param_1`. |

## 5. Chamadas Importantes
| Endereço | Nome / Assinatura | Provável Função |
| :--- | :--- | :--- |
| `FUN_100138db` | `void (int entity)` | Atualização base da entidade (física, IA genérica, animação). |
| `FUN_10026b5f` | `int ()` | **Getter de Contexto do Frame:** Obtém input do usuário, matriz da câmera, ou delta time. Retorna `undefined4` (handle/ponteiro/valor). |
| `FUN_100138bb` | `void (int context)` | **Aplicador de Input/Controle:** Aplica o contexto obtido (ex: movimento do jogador) na entidade principal. |
| `FUN_1002749b` | `void (int entity)` | Finalização da entidade (submissão de render, update de bounding box, networking). |

## 6. Pseudocódigo Limpo

```c
// Globals
Entity* g_pEntidadePrincipal; // DAT_100faa80

void ProcessarEntidadePrincipal(Entity* pEntidade)
{
    // 1. Atualização base (comum a todas entidades)
    AtualizarEntidadeBase(pEntidade); // FUN_100138db

    // 2. Lógica exclusiva para o Jogador Local / Entidade Principal
    if (pEntidade == g_pEntidadePrincipal)
    {
        // Obtém estado de input / câmera / tempo do frame
        void* pContextoFrame = ObterContextoFrame(); // FUN_10026b5f
        
        // Aplica controle na entidade principal
        AplicarControlePrincipal(pContextoFrame);    // FUN_100138bb
    }

    // 3. Finalização comum (render, bounds, etc)
    FinalizarEntidade(pEntidade); // FUN_1002749b
}
```