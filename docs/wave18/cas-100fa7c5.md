# Relatório de Análise de Função Descompilada

## 1. Identificação da Função
- **Nome Provável**: `String_CompareNoCase` (Comparação de Strings Ignorando Maiúsculas/Minúsculas).
- **Razão**: A lógica itera sobre duas strings (`ushort*`), converte caracteres para um "case" comum (minúsculo) antes de comparar, e retorna a diferença numérica entre caracteres divergentes. O uso de `ushort` sugere strings amplas (Unicode ou DBCS), comuns no motor Blitz3D paraTexto.

## 2. Parâmetros
- `param_1` (`ushort*`): Ponteiro para a primeira string (Fonte A).
- `param_2` (`ushort*`): Ponteiro para a segunda string (Fonte B).
- `param_3` (`int`): Comprimento máximo de caracteres a comparar ou tamanho do buffer.

## 3. Globais e Estruturas Identificadas
- **`DAT_101333a8`**: Variável global de configuração de localidade (flag).
    - Valor 0: Usa lógica de conversão simples padrão do C (ASCII).
    - Valor não-zero: Usa rotinas de localidade específicas do sistema.
- **`DAT_1016a5b8`**: Estrutura de dados de localidade (Locale Object).
    - Offset `0x04` (`DAT_1016a5b4`): Flag indicando sucesso na inicialização/validação da localidade.
- **`DAT_1010013c` / `DAT_10100138`**: Ponteiros de função (vtable) para `Acquire` (Lock) e `Release` (Unlock) da estrutura de localidade, sugerindo acesso *thread-safe* a recursos compartilhados.
- **` FUN_100fa8bd`**: Função auxiliar de conversão de caractere (provavelmente `tolower` ou equivalente Unicode).

## 4. Passo a Passo da Execução
1.  **Inicialização**: Zera o resultado (`iVar3`). Se o comprimento (`param_3`) for 0, retorna imediatamente.
2.  **Verificação de Localidade**:
    - Verifica a global `DAT_101333a8`.
    - **Caminho A (Padrão/Simples)**:
        - Entra em loop comparando os ponteiros.
        - Converte caracteres ASCII (A-Z) para minúsculo somando `0x20` (32).
        - Interrompe se os caracteres diferem, se o comprimento acaba, ou se encontra um terminador nulo (`0`).
    - **Caminho B (Localidade/Sistema)**:
        - Obtém um bloqueio (`Acquire`) na estrutura de localidade.
        - Verifica se a localidade está pronta (`DAT_1016a5b4`). Se não, trata o erro.
        - Usa `FUN_100fa8bd` para converter caracteres (provavelmente tabelas mais complexas).
        - Libera o bloqueio (`Release`) ao finalizar.
3.  **Cálculo do Retorno**:
    - Calcula `iVar3 = caractere_A - caractere_B` (convertidos).
    - Retorna `0` se iguais, ou a diferença numérica se diferentes.

## 5. Chamadas Importantes
- `FUN_100fa8bd(uVar)`: **Função de Mapeamento de Caractere**. Inferência: Converte caractere para minúsculo baseado na localidade atual.
- `(*DAT_1010013c)(&DAT_1016a5b8)`: **Lock/Acquire**. Garante segurança de thread.
- `(*DAT_10100138)(&DAT_1016a5b8)`: **Unlock/Release**.
- `FUN_1009de63(0x13)` / `FUN_1009dec4(0x13)`: Inferência: Manipulação de código de erro ou estado interno do sistema (opcode `0x13`).

## 6. Pseudocódigo Limpo

```c
// Inferência: Função auxiliar de conversão case
ushort ToLowerLocale(ushort c);

int String_CompareNoCase(ushort *strA, ushort *strB, int length) {
    ushort charA, charB;
    int result = 0;

    if (length == 0) return 0;

    // Verifica se há uma tabela de localidade definida
    if (g_LocaleMode == 0) {
        // Modo Rápido (Apenas ASCII)
        do {
            charA = *strA;
            // Converte A-Z (0x41-0x5A) para a-z
            if (charA >= 'A' && charA <= 'Z') charA += 32;

            charB = *strB;
            if (charB >= 'A' && charB <= 'Z') charB += 32;

            strA++;
            strB++;
            length--;

        } while (length != 0 && charA != 0 && charA == charB);

    } else {
        // Modo Seguro (Localidade do Sistema)
        AcquireLock(&g_LocaleStruct);
        bool localeReady = (g_LocaleStruct.ReadyFlag != 0);

        if (localeReady) {
            // Caminho normal
            do {
                charA = ToLowerLocale(*strA);
                charB = ToLowerLocale(*strB);
                strA++; strB++; length--;
                if (length == 0 || charA == 0) break;
            } while (charA == charB);
            ReleaseLock(&g_LocaleStruct);
        } else {
            // Caminho de erro ou fallback
            ReleaseLock(&g_LocaleStruct);
            HandleError(0x13); // Inferência: Erro de runtime
            // Loop de fallback pode ocorrer aqui ou retornar erro
            // O código descompilado sugere lógica complexa de recuperação ignorada aqui por simplificação
        }
    }

    result = (int)charA - (int)charB;
    return result;
}
```