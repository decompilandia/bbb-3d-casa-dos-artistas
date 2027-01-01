# Relatório de Análise: `FUN_100af0d5`

## 1. Nome Provável
**`VerifyFileHeader`** ou **`CheckBMagic`** (inferência)  
*Função que verifica se os primeiros bytes de um buffer/stream correspondem à assinatura "BM" (0x424D), típica de arquivos Bitmap (BMP) ou recursos Blitz3D.*

---

## 2. Parâmetros
| Nome (Ghidra) | Tipo | Nome Sugerido | Descrição |
| :--- | :--- | :--- | :--- |
| `param_1` | `undefined4 *` | `pStreamVTable` / `pInterface` | Ponteiro para uma tabela de funções virtuais (vtable) de um objeto stream/arquivo. O primeiro entrada (`*param_1`) é o método `Read`. |
| `param_2` | `undefined4` | `pStreamObject` / `thisPtr` | Ponteiro para a instância do objeto stream (passado como `thiscall`/`ecx` para o método de leitura). |

---

## 3. Passo a Passo
1.  **Prepara Assinatura Esperada**: Carrega o valor `0x4D424142` ("ABMB" em little-endian) na variável local `local_8`. Os bytes relevantes para "BM" (0x42, 0x4D) estão nos 2 bytes menos significativos (offset 0) e nos 2 bytes seguintes (offset 2) da variável.
2.  **Lê Dados do Stream**: Chama o método `Read` (primeira entrada da vtable `param_1`) passando:
    *   Buffer de destino: Endereço de `param_2 + 2` (2 bytes após o ponteiro do objeto, inferência: buffer temporário na stack ou estrutura do objeto).
    *   Tamanho do elemento: `1`.
    *   Contagem: `2` (lê 2 bytes).
    *   Contexto/Objeto: `param_2`.
3.  **Primeira Comparação (Offset 2)**: Compara os 2 bytes lidos (em `&param_2 + 2`) com os 2 bytes em `&local_8 + 2` (bytes `0x41 0x42` / "AB").
    *   Se iguais, retorna `true`.
4.  **Segunda Comparação (Offset 0)**: Se a primeira falhou, compara os 2 bytes lidos com o início de `local_8` (bytes `0x42 0x4D` / "BM").
    *   Retorna `true` se iguais, `false` caso contrário.

---

## 4. Globais / Estruturas (Offsets)
*Nenhuma variável global acessada diretamente.*
**Estrutura de Stream Inferida (param_1 / param_2):**
*   `param_1` (VTable):
    *   Offset `+0x0`: `Read(void *buffer, int size, int count, void *thisPtr)`
*   `param_2` (Instância/Buffer):
    *   Offset `+0x2`: Buffer de leitura temporário de 2 bytes (inferência baseada em `&param_2 + 2`).

**Constante Local (`local_8`):**
*   Valor: `0x4D424142`
*   Layout em Memória (Little Endian):
    *   Offset `+0`: `0x42` ('B')
    *   Offset `+1`: `0x4D` ('M')
    *   Offset `+2`: `0x41` ('A')
    *   Offset `+3`: `0x42` ('B')

---

## 5. Chamadas Importantes
| Endereço / Função | Convenção | Descrição |
| :--- | :--- | :--- |
| `(*(code *)*param_1)` | `thiscall` (inferência) | **Método `Read` do Stream**. Lê 2 bytes para o buffer em `&param_2 + 2`. |
| `_memcmp` | `cdecl` | Comparação de memória padrão (2 bytes). |

---

## 6. Pseudocódigo Limpo

```c
// Verifica se o stream atual começa com a assinatura "BM" (Bitmap) 
// ou "AB" (possível variante/recurso interno).
// Retorna true se encontrar uma das assinaturas nos próximos 2 bytes.
bool VerifyFileHeader(StreamVTable *pVTable, StreamObject *pStream)
{
    // Constante "ABMB" (0x4D424142) -> Bytes: 'B','M','A','B'
    // Offset 0: "BM" (Assinatura BMP padrão)
    // Offset 2: "AB" (Assinatura alternativa)
    const uint32_t expectedSigs = 0x4D424142; 
    char readBuffer[2]; // Mapeado para &param_2 + 2 na stack original

    // 1. Tenta ler 2 bytes do stream
    // VTable[0] = Read(buffer, elementSize, count, thisPtr)
    pVTable->Read(readBuffer, 1, 2, pStream);

    // 2. Verifica assinatura alternativa "AB" (offset 2 da constante)
    if (memcmp(readBuffer, (char*)&expectedSigs + 2, 2) == 0) {
        return true;
    }

    // 3. Verifica assinatura padrão "BM" (offset 0 da constante)
    if (memcmp(readBuffer, &expectedSigs, 2) == 0) {
        return true;
    }

    return false;
}
```