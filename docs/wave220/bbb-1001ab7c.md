# Relatório de Análise: `FUN_1001ab7c`

## 1. Assinatura e Nome Provável
| Item | Detalhe |
| :--- | :--- |
| **Endereço** | `0x1001AB7C` |
| **Convenção** | `__thiscall` (método de instância C++) |
| **Nome Provável** | `Entity::SetVisible` ou `Entity::Show` (inferência) |
| **Retorno** | `void` |

## 2. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `ECX` / `param_1` | `this` | `Entity*` | Ponteiro para a instância da entidade (estrutura base do Blitz3D). |
| Stack `[esp+4]` | `param_2` | `int` / `bool` | Valor de visibilidade (geralmente `1`=true/visível, `0`=false/oculto). |

## 3. Passo a Passo (Análise Lógica)
1.  **Acesso ao Componente Gráfico**: Lê o ponteiro no offset `+0x8` da estrutura `this` (`param_1`). Em Blitz3D, este offset tipicamente aponta para a estrutura interna de renderização/link da entidade (ex: `TEntity::render_node` ou ponteiro para `BBEntity` interno).
2.  **Chamada Interna**: Invoca `FUN_1001c05e` passando:
    *   O ponteiro do componente gráfico (lido no passo 1).
    *   Constante `1` (provavelmente *flag* de operação "Set Visibility" ou índice de propriedade).
    *   O valor `param_2` recebido como argumento (estado de visibilidade desejado).
3.  **Retorno**: Finaliza a função sem valor de retorno.

## 4. Globais, Estruturas e Offsets
| Offset | Contexto | Uso na Função |
| :--- | :--- | :--- |
| `+0x8` | `Entity` (this) | **Campo Crítico**: Ponteiro para estrutura de renderização/gráfico interno (`GraphNode*` ou similar). Acesso: `*(undefined4 *)(param_1 + 8)`. |

> **Nota (inferência)**: Em engines Blitz3D (BBB3D), o layout padrão de `TEntity` costuma ter o ponteiro para o nó gráfico (`TGraphNode*` ou `BBEntity*`) no offset `0x8`. A função `FUN_1001c05e` é provavelmente o dispatcher interno `GraphNode::SetProperty` ou `Entity::SetVisibleInternal`.

## 5. Chamadas Importantes
| Endereço | Nome/Assinatura | Papel |
| :--- | :--- | :--- |
| `0x1001C05E` | `FUN_1001c05e(void* graph_node, int flag, int value)` | **Setter Genérico/Interno**: Aplica a propriedade (visibilidade) no nó gráfico de baixo nível. |

## 6. Pseudocódigo Limpo (C++)

```cpp
// Estrutura inferida da Entidade (Blitz3D TEntity layout parcial)
struct Entity {
    // +0x0: VTable / TypeInfo
    // +0x4: Flags / Parent / List pointers
    void* render_node;      // Offset +0x8: Ponteiro para nó gráfico interno (TGraphNode/BBEntity)
    // ... outros campos
};

// Dispatcher interno de propriedades do nó gráfico (inferência)
extern "C" void __cdecl GraphNode_SetProperty(void* graph_node, int property_id, int value);

// 0x1001AB7C
void __thiscall Entity::SetVisible(Entity* this, int visible)
{
    // Delega para o sistema gráfico de baixo nível
    // property_id == 1 geralmente mapeia para "Visibility" / "Render Enable"
    GraphNode_SetProperty(this->render_node, 1, visible);
}
```