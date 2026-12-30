# Relatório de `FUN_1005ade0`

## Nome provável (inferência)
`LerProcessarPontos3D` / `ProcessarListaPontosStream`: lê uma lista de pontos 3D de um stream global, aplica uma transformação opcional e envia cada ponto para `FUN_10078d00`.

## Assinatura
`void FUN_1005ade0(void)` — sem parâmetros explícitos; usa estado global.

## Passo a passo
1. Lê 2 bytes do stream global (`DAT_1012be88`, método no offset `+0x18`) em uma área local; esse valor é interpretado como um `short` com a quantidade de pontos (inferência).
2. Enquanto o contador não for zero (inferência sobre a forma original do loop), para cada ponto:
   - Limpa campos locais de uma estrutura/vértice temporária.
   - Define valores padrão, incluindo `uStack_30 = -1` e `uStack_1c = 0xFF` (inferência: cor/alpha ou flags).
   - Lê 12 bytes (3 floats) do stream em `fStack_48`, `fStack_44`, `fStack_40` (posição XYZ).
   - Se `DAT_1012be69 != 0`, aplica a transformação 3x4 armazenada nos globals `DAT_1012be38..DAT_1012be64` à posição lida.
   - Chama `FUN_10078d00(&fStack_48)` com o ponto transformado/não transformado.
3. Retorna quando todos os pontos foram processados.

## Globais / estruturas (offsets)
| Símbodo | Offset/Endereço | Papel inferido |
|---|---:|---|
| `DAT_1012be88` | `0x1012be88` | Ponteiro para objeto stream/leitor; `+0x18` é método de leitura `Read(dest, tamanho)` |
| `DAT_1012be69` | `0x1012be69` | Flag booleana: aplica transformação se diferente de zero |
| `DAT_1012be38` | `0x1012be38` | Início de matriz/transformação 3x4 (12 floats) |
| `_DAT_1012be3c` | `0x1012be3c` | Elemento da transformação |
| `_DAT_1012be40` | `0x1012be40` | Elemento da transformação |
| `_DAT_1012be44` | `0x1012be44` | Elemento da transformação |
| `_DAT_1012be48` | `0x1012be48` | Elemento da transformação |
| `_DAT_1012be4c` | `0x1012be4c` | Elemento da transformação |
| `_DAT_1012be50` | `0x1012be50` | Elemento da transformação |
| `_DAT_1012be54` | `0x1012be54` | Elemento da transformação |
| `_DAT_1012be58` | `0x1012be58` | Elemento da transformação |
| `_DAT_1012be5c` | `0x1012be5c` | Translação/termo constante da transformação |
| `_DAT_1012be60` | `0x1012be60` | Translação X final |
| `_DAT_1012be64` | `0x1012be64` | Translação Y final |

Estrutura local inferida para o ponto/vértice (início em `&fStack_48`):
- offset `+0x00`: `float x`
- offset `+0x04`: `float y`
- offset `+0x08`: `float z`
- offsets seguintes: campos limpos/default (normal, cor, flags etc.), não totalmente identificados

## Chamadas importantes
- `(**(code **)(DAT_1012be88 + 0x18))(&local_5c, 2)` — leitura do contador de pontos (inferência).
- `(**(code **)(DAT_1012be88 + 0x18))(&fStack_48, 0xc)` — leitura da posição 3D (3 floats).
- `FUN_10078d00(&fStack_48)` — processamento/consumo do ponto (inferência: `AddVertex`, `ProcessPoint`, etc.).

## Pseudocódigo limpo
```c
void FUN_1005ade0(void)
{
    short count;

    streamRead(&count, 2); // via DAT_1012be88 + 0x18; inferência

    while (count != 0) { // forma original inferida
        // count--; // inferido
        Vertex v;

        // defaults inferidos
        v.normal_x = 0.0f;
        v.normal_y = 0.0f;
        v.normal_z = 0.0f;
        v.field_... = 0;
        v.color_or_flags = -1; // 0xFFFFFFFF
        v.alpha_or_flag = 0xFF;

        streamRead(&v.x, 12); // x, y, z

        if (DAT_1012be69 != 0) {
            float x = v.x;
            float y = v.y;
            float z = v.z;

            float nx = _DAT_1012be3c * x + _DAT_1012be48 * y + _DAT_1012be54 * z;
            float ny = _DAT_1012be40 * x + _DAT_1012be4c * y + _DAT_1012be58 * z;
            float nz = _DAT_1012be5c
                     + DAT_1012be38 * x
                     + _DAT_1012be44 * y
                     + _DAT_1012be50 * z;

            v.y = _DAT_1012be60 + nx;
            v.z = _DAT_1012be64 + ny;
            v.x = nz;
        }

        FUN_10078d00(&v);
    }
}
```

Observação: o decompilado original apresenta aritmética de ponteiro aparentemente inconsistente no controle do loop; a interpretação como contador `short` lido do stream é uma inferência.