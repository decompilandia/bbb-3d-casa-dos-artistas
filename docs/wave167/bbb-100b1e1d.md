## Relatório de Análise: `FUN_100b1e1d`

### 1. Nome Provável
**`CalcularPosicaoInterpoladaComSeno`** ou **`InterpolarComOnda`** (inferência)
*Base: A função calcula uma interpolação linear entre `param_1` e `param_2` ponderada pelo resultado de `FUN_10004d83` (provavelmente uma tabela de seno/cosseno ou função de easing) aplicado à diferença de ângulos/índices (`param_3`, `param_4`).*

---

### 2. Parâmetros
| Reg/Stack | Nome Sugerido | Tipo | Descrição (inferência) |
| :--- | :--- | :--- | :--- |
| `param_1` | `valorInicial` | `int` | Valor de saída correspondente ao início do intervalo de interpolação (`param_3`). |
| `param_2` | `valorFinal` | `int` | Valor de saída correspondente ao fim do intervalo de interpolação (`param_4`). |
| `param_3` | `anguloInicialIdx` | `uint` | Índice/ângulo inicial (máscara `0x7FFF` sugere 15 bits, formato fixo ou tabela de 32768 entradas). |
| `param_4` | `anguloFinalIdx` | `uint` | Índice/ângulo final (mesmo formato de `param_3`). |
| `param_5` | `valorAlvo` | `int` | Valor de entrada atual para o qual se deseja interpolar a saída (geralmente entre `param_1` e `param_2`). |

---

### 3. Passo a Passo (Lógica Interna)
1.  **Calcula Delta de Índice/Ângulo**: Subtrai `param_3` de `param_4` (ambos mascarados com `0x7FFF` para wrap-around de 15 bits). Resultado em `iVar2`.
2.  **Obtém Fator de Curva (Seno/Easing)**: Chama `FUN_10004d83(iVar2)`. Provavelmente retorna `sin(iVar2 * fator)` ou valor de tabela de seno normalizado (ex: 0 a 1 ou 0 a 32767). Resultado em `iVar1`.
3.  **Calcula Peso Linear**: Multiplica o fator da curva (`iVar1`) pela distância do valor alvo (`param_5 - param_1`).
4.  **Normaliza pelo Intervalo Total**: Divide o resultado pelo intervalo total de entrada (`param_2 - param_1`). Isso mapeia `param_5` para um fator 0.0-1.0 escalado pela curva.
5.  **Ajusta Sinal**: Se o delta original (`iVar2`) for negativo, inverte o sinal do resultado (`iVar1 = -iVar1`).
6.  **Retorna Offset Final**: Soma o índice inicial mascarado (`param_3 & 0x7FFF`) ao offset calculado (`iVar1`).

---

### 4. Globais / Estruturas / Offsets
*Nenhum acesso a globais ou estruturas identificado diretamente no corpo da função.*
*   **Constante `0x7FFF`**: Máscara de 15 bits (32767). Sugere sistema de ângulos fixos (ex: Blitz3D usa graus * 100 ou unidades próprias) ou índices de tabela de seno de tamanho $2^{15}$.

---

### 5. Chamadas Importantes
| Endereço | Nome Original | Nome Sugerido | Convenção | Descrição (inferência) |
| :--- | :--- | :--- | :--- | :--- |
| `0x10004d83` | `FUN_10004d83` | `ObterSenoTabela` / `CalcularFatorCurva` | `cdecl` (inferência) | Recebe delta de ângulo/índice (`int`). Retorna `int` (provavelmente valor de seno escalado, ex: 0 a 32767 ou fixed-point). |

---

### 6. Pseudocódigo Limpo (C)

```c
// Inferência: Tipos e nomes baseados no uso de máscara 0x7FFF e aritmética de interpolação.
// FUN_10004d83 assume-se retornar valor proporcional ao seno do delta (fixed-point ou int escalado).

int CalcularPosicaoInterpoladaComSeno(
    int valorInicial,      // param_1
    int valorFinal,        // param_2
    uint anguloInicialIdx, // param_3 (mascarado 15 bits)
    uint anguloFinalIdx,   // param_4 (mascarado 15 bits)
    int valorAlvo          // param_5
) {
    // 1. Delta angular/índice com wrap-around de 15 bits
    int deltaAngulo = (int)(anguloFinalIdx & 0x7FFF) - (int)(anguloInicialIdx & 0x7FFF);

    // 2. Fator de interpolação não-linear (Seno/Easing)
    //    Provavelmente: return g_SenoTable[deltaAngulo] ou sin(fixed_to_rad(deltaAngulo)) * ESCALA
    int fatorCurva = ObterSenoTabela(deltaAngulo); // FUN_10004d83

    // 3. Interpolação ponderada pela curva
    //    Mapeia 'valorAlvo' (entre valorInicial e valorFinal) para o domínio da curva
    int intervaloEntrada = valorFinal - valorInicial;
    
    // Proteção contra divisão por zero (não presente no asm original, mas implícito)
    if (intervaloEntrada == 0) return (anguloInicialIdx & 0x7FFF);

    int offsetCurva = (fatorCurva * (valorAlvo - valorInicial)) / intervaloEntrada;

    // 4. Ajuste de direção (sentido horário/anti-horário)
    if (deltaAngulo < 0) {
        offsetCurva = -offsetCurva;
    }

    // 5. Resultado final: índice base + offset calculado
    return (anguloInicialIdx & 0x7FFF) + offsetCurva;
}
```

---

### 7. Observações Finais
*   A função parece implementar **interpolação angular com easing senoidal** (inferência).
*   O uso de `0x7FFF` é característico de **Blitz3D** (ângulos internos em "Blitz Degrees" onde 360° = 32768 unidades, ou índices de tabela de seno de 32k entradas).
*   `param_5` age como o "t" (tempo/posição) normalizado disfarçado de valor absoluto entre `param_1` e `param_2`.
*   A divisão inteira `(a * b) / c` sugere aritmética **fixed-point** ou inteira pura, típica de engine da época (Blitz3D/BBB3D).