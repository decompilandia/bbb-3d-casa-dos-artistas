# Relatório de Análise: `FUN_100bd7bf`

## 1. Nome Provável
`Entity_SetFlagAndByte` ou `Object_SetStateFlag` (inferência)

## 2. Parâmetros
| Nome (Original) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `int` | `entityPtr` | Ponteiro para a estrutura da entidade/objeto (verificação de nulo). |
| `param_2` | `int` | `targetPtr` | Ponteiro para a estrutura alvo a ser modificada (verificação de nulo). |
| `param_3` | `undefined1` (byte) | `valueByte` | Valor de 1 byte a ser escrito no offset `0x2C`. |

## 3. Passo a Passo
1.  **Validação de Ponteiros**: Verifica se `param_1` **E** `param_2` são diferentes de zero (não nulos).
2.  **Modificação de Flags (Offset `+9`)**: Se válidos, realiza uma operação **OR** bit a bit (`|= 8`) no byte localizado no offset `+9` de `param_2`. Isso ativa o bit 3 (valor `0x08`) mantendo os demais bits inalterados.
3.  **Escrita de Byte (Offset `+0x2C`)**: Escreve o valor de `param_3` diretamente no offset `+0x2C` de `param_2`.
4.  **Retorno**: Função `void`, retorna imediatamente após as escritas.

## 4. Globais / Estruturas (Offsets)
*Nenhuma variável global acessada diretamente. Acesso via ponteiros (`param_2`).*

| Offset (Hex) | Offset (Dec) | Tamanho | Operação | Significado Provável (inferência) |
| :--- | :--- | :--- | :--- | :--- |
| `+0x09` | `+9` | 1 Byte (`byte`) | Leitura/Escrita (`|= 8`) | **Flags de Estado/Comportamento**. Bit 3 (`0x08`) ativado (ex: "Ativo", "Visível", "Colidível", "Processar IA"). |
| `+0x2C` | `+44` | 1 Byte (`undefined1`) | Escrita | **Campo de Dados Genérico / Sub-estado / ID de Textura / Timer Byte**. Recebe valor passado por parâmetro. |

**Estrutura Inferida (Parcial) para `param_2`**:
```c
struct TargetStruct {
    // ... 0x00 a 0x08 ...
    uint8_t flags_0x09;      // Offset 0x09: Flags de status (Bit 3 manipulado aqui)
    // ... 0x0A a 0x2B ...
    uint8_t data_0x2C;       // Offset 0x2C: Dado configurável via param_3
    // ...
};
```

## 5. Chamadas Importantes
*Nenhuma chamada de função externa ou interna identificada neste trecho.* Operações são intrínsecas (escrita de memória direta).

## 6. Pseudocódigo Limpo

```c
void Entity_SetFlagAndByte(int entityPtr, int targetPtr, uint8_t valueByte)
{
    // Verifica se ambos os ponteiros são válidos (não nulos)
    if (entityPtr != 0 && targetPtr != 0)
    {
        // Ativa a flag 0x08 (Bit 3) no offset 0x09 da estrutura alvo
        // (inferência: flag de ativação, visibilidade ou processamento)
        *(uint8_t *)(targetPtr + 0x09) |= 0x08;

        // Define o byte no offset 0x2C com o valor passado
        // (inferência: estado específico, ID, ou parâmetro de configuração)
        *(uint8_t *)(targetPtr + 0x2C) = valueByte;
    }
}
```