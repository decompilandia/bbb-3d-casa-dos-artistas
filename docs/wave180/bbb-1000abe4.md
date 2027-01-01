## Relatório de Análise: `FUN_1000abe4` (Escala de Resultado)

### 1. Assinatura e Nome Provável
| Item | Detalhe |
|------|---------|
| **Nome Original** | `FUN_1000abe4` |
| **Nome Sugerido** | `ScaleCalculationResult` / `ApplyGlobalScaleFactor` |
| **Convenção de Chamada** | `__cdecl` (padrão x86, parâmetros na pilha, limpeza pelo chamador) |
| **Retorno** | `float10` (ponto flutuante estendido 80-bit / `long double`) |
| **Parâmetros** | `param_1` (`undefined4`), `param_2` (`undefined4`), `param_3` (`undefined4`) — **provavelmente 3 floats ou inteiros** passados para a sub-rotina de cálculo base. |

---

### 2. Passo a Passo (Lógica de Alto Nível)
1.  **Chamada de Cálculo Base**: Invoca `FUN_1000a5ae` repassando os três parâmetros de entrada (`param_1`, `param_2`, `param_3`).
2.  **Recuperação de Fator Global**: Carrega o valor do global `_DAT_100fa90c` (endereço `0x100FA90C`).
3.  **Aplicação de Escala**: Multiplica o resultado bruto da sub-rotina pelo fator global.
4.  **Retorno**: Devolve o valor escalado em `ST(0)` (registrador de topo da FPU x87).

---

### 3. Globais e Estruturas (Offsets)
| Endereço | Símbolo Ghidra | Tipo Inferido | Descrição |
|----------|----------------|---------------|-----------|
| `0x100FA90C` | `_DAT_100fa90c` | `float` / `double` | **Fator de escala global** (ex.: conversão de unidades, sensibilidade, coeficiente de física). O prefixo `_` indica sobreposição de símbolos menores no mesmo endereço. |

> **Nota**: Não há acesso a estruturas (`struct`) visível neste trecho; a função atua como *wrapper* de escala.

---

### 4. Chamadas Importantes
| Endereço | Função | Propósito Inferido |
|----------|--------|---------------------|
| `0x1000A5AE` | `FUN_1000a5ae` | **Cálculo bruto** (geometria, interpolação, física, etc.). Recebe os mesmos 3 parâmetros. |

---

### 5. Pseudocódigo Limpo (C Anotado)
```c
/* 
 * Aplica um fator de escala global ao resultado de um cálculo base.
 * Provavelmente usado para converter coordenadas locais -> mundo,
 * ajustar sensibilidade de input ou normalizar unidades de física.
 */
long double ScaleCalculationResult(float param_1, float param_2, float param_3)
{
    // 1. Executa cálculo base (inferência: param_1..3 são floats)
    long double rawResult = BaseCalculation(param_1, param_2, param_3); // FUN_1000a5ae

    // 2. Recupera fator global (endereço 0x100FA90C)
    extern float g_GlobalScaleFactor; // _DAT_100fa90c

    // 3. Retorna valor escalado
    return rawResult * (long double)g_GlobalScaleFactor;
}

/* Declaração da sub-rotina chamada (assinatura inferida) */
long double BaseCalculation(float p1, float p2, float p3); // 0x1000A5AE
```

---

### 6. Observações e Inferências
- **(inferência)** Tipos dos parâmetros assumidos como `float` (32-bit) por serem `undefined4` e passados a uma rotina de ponto flutuante.
- **(inferência)** `_DAT_100fa90c` é `float` (32-bit) promovido a `float10` na multiplicação; pode ser `double` se o alinhamento permitir.
- **(inferência)** A função é *pura* (sem side-effects visíveis): apenas compõe `BaseCalculation * GlobalScale`.
- **Otimização**: Em builds *release* o compilador costuma inlinar esta rotina; sua existência sugere compilação *debug* ou separação de módulos (DLL/EXE).