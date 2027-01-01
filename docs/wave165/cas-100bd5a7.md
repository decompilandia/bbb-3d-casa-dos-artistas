# Relatório de Análise: `FUN_100bd5a7`

## 1. Informações Gerais
*   **Endereço:** `0x100bd5a7`
*   **Convenção de Chamada:** `__cdecl` (padrão Ghidra x86)
*   **Tipo de Retorno:** `void`

## 2. Nome Provável
*   **`Entity_SetTargetProperties`** (inferência)
*   **`BBEntity_SetTargetInfo`** (inferência)
*   *Rationale:* A função configura campos específicos (offsets `0x64`, `0x68`, `0x6C`) em uma estrutura de entidade (`param_2`) com valores passados como argumentos (`param_3`, `param_4`, `param_5`), além de setar uma flag no offset `0x9`. O nome reflete a ação de definir propriedades de "alvo" (target) ou destino.

## 3. Parâmetros
| Reg/Stack | Nome | Tipo | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `entityA` | `int` (ptr) | Ponteiro para uma estrutura de entidade (verificação de nulo). Parece ser o "chamador" ou "dono", mas **não é usado** no corpo da função além do check de nulo. |
| `param_2` | `targetEntity` | `int` (ptr) | Ponteiro para a estrutura de entidade que será modificada (o "alvo"). |
| `param_3` | `targetPtr1` | `undefined4` (ptr/int) | Valor escrito no offset `0x64` (100). Provavelmente ponteiro para outra entidade ou dado de target. |
| `param_4` | `targetPtr2` | `undefined4` (ptr/int) | Valor escrito no offset `0x68` (104). Provavelmente segundo ponteiro de target ou dado auxiliar. |
| `param_5` | `targetByte` | `undefined1` (byte/bool) | Valor escrito no offset `0x6C` (108). Provavelmente um tipo de target, flag de estado ou enum. |

## 4. Análise Passo a Passo
1.  **Validação de Entrada:** Verifica se `param_1` (**entityA**) **E** `param_2` (**targetEntity**) são diferentes de zero (não nulos). Se algum for nulo, a função retorna imediatamente sem fazer nada.
2.  **Set Flag (Offset `0x9`):** Realiza um `OR` bit a bit no byte no offset `0x9` de `targetEntity` com o valor `1`. Seta a **bit 0** (flag `0x1`).
    *   *Significado provável:* Marca a entidade como "tem alvo válido", "em combate", "target locked" ou similar.
3.  **Escrita Offset `0x64` (100):** Armazena `param_3` (`targetPtr1`) como `undefined4` (32 bits).
4.  **Escrita Offset `0x68` (104):** Armazena `param_4` (`targetPtr2`) como `undefined4` (32 bits).
5.  **Escrita Offset `0x6C` (108):** Armazena `param_5` (`targetByte`) como `undefined1` (8 bits).
6.  **Retorno:** Fim da função.

## 5. Globais, Estruturas e Offsets (Mapeamento de Memória)
Nenhuma variável global acessada diretamente. Acesso exclusivo via ponteiro `param_2` (estrutura de Entidade).

### Estrutura Inferida: `BBEntity` (ou `TEntity`) - Parcial
| Offset (Hex) | Offset (Dec) | Tamanho | Tipo | Descrição Inferida |
| :--- | :--- | :--- | :--- | :--- |
| `0x09` | 9 | 1 Byte | `byte` / `flags` | **Flags de estado da entidade.** Bit 0 (`0x1`) setado aqui. |
| `0x64` | 100 | 4 Bytes | `void*` / `int` | **Target Data 1** (provavelmente ponteiro para entidade alvo primária). |
| `0x68` | 104 | 4 Bytes | `void*` / `int` | **Target Data 2** (ponteiro secundário ou dados auxiliares). |
| `0x6C` | 108 | 1 Byte | `byte` / `enum` | **Target Type / State** (tipo do alvo, prioridade, ou sub-estado). |

> **Nota:** O offset `0x9` está muito no início da estrutura (provavelmente após vtable ou campos básicos de ID/tipo). Os offsets `0x64`+`0x68`+`0x6C` formam um bloco contíguo de 12 bytes (3 * 4 bytes alinhados, embora o último seja 1 byte), sugerindo uma subestrutura `TargetInfo` aninhada ou campos agrupados.

## 6. Chamadas Importantes (Call Graph)
*   **Nenhuma.** Função *leaf* (folha) — não chama nenhuma outra função. Apenas manipulação de memória direta.

## 7. Pseudocódigo Limpo (C Style)

```c
// Inferência: Define informações de target (alvo) em uma entidade.
// param_1 (entityA) é verificado mas não utilizado no corpo (inferência: validação de dono/contexto).
void Entity_SetTargetInfo(Entity* entityA, Entity* targetEntity, void* targetPtr1, void* targetPtr2, uint8_t targetType)
{
    // Validação de ponteiros nulos
    if (entityA == NULL || targetEntity == NULL) {
        return;
    }

    // Seta flag no offset 0x9 (Bit 0 = 0x1)
    // Inferência: Flag "HasTarget" / "TargetLocked" / "InCombat"
    targetEntity->flags_0x9 |= 0x01;

    // Preenche bloco de dados de target (offsets 0x64 a 0x6C)
    targetEntity->targetPtr1_0x64 = targetPtr1;  // Offset 0x64 (100)
    targetEntity->targetPtr2_0x68 = targetPtr2;  // Offset 0x68 (104)
    targetEntity->targetByte_0x6C = targetType;  // Offset 0x6C (108)
}
```

## 8. Observações Finais
*   **Param_1 não utilizado:** O parâmetro `param_1` é verificado mas nunca desreferenciado. Isso sugere que a função pode ter sido destinada a ser um método de instância (`thiscall`) onde `param_1` seria o `this` (entityA), mas compilada como `cdecl` estática, ou que a verificação serve para garantir que o "ator" existe antes de modificar o "alvo".
*   **Alinhamento:** A escrita de `undefined4` em `0x64` e `0x68` e `undefined1` em `0x6C` indica que a estrutura original em C provavelmente define esses campos sequencialmente (ex: `Entity* target; Entity* target2; char targetType;`), com padding natural do compilador após o byte se houver campos seguintes.
*   **Contexto BBB3D:** Em jogos Blitz3D, manipulação direta de offsets de entidade é comum em código de engine ou wrappers C++ que estendem a funcionalidade do Blitz Basic.