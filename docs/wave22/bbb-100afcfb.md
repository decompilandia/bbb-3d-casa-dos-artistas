# Relatório de Análise de Função Descompilada (Blitz3D / FMOD)

## 1. Identificação
*   **Nome Provável:** `Internal_OGG_Stage_Factorization` ou `FFT_Factorize_Generator`.
*   **Contexto:** A presença da string `s_C__dev_fmod360src_ogg_vorbis...` e endereços de dados estáticos indica que esta função pertence ao sistema de áudio (FMOD) integrado ao jogo, especificamente relacionado à decodificação OGG Vorbis.
*   **Objetivo:** A função é um gerador (yield-like) que fatora um número inteiro (o tamanho de um bloco de áudio ou janela FFT) em números primos ou fatores inteiros convenientes para processamento em loop.

## 2. Parâmetros
*   **`param_1` (int):** Tamanho do dado ou tamanho da janela (ex: 256, 512, 1024 amostras). Recebido inicialmente em `local_8`.
*   **`param_2` (int):** Ponteiro para um buffer de dados de amostras de áudio (float*), usado no estágio final para pré-processamento.
*   **`param_3` (float*):** Ponteiro de saída para uma estrutura/lista de fatores inteiros encontrados.

## 3. Dependências e Globais
*   **`s_C__dev_fmod... + 0x30`:** Referência a uma tabela de constantes (provavelmente uma lista de números primos ou incrementos inteiros) usada para fatoração.
*   **`_DAT_100f5cb0`:** Provável valor constante (ex: `2 * PI` ou fator de escala $2\pi/N$). Usado para calcular a escala angular.
*   **`_DAT_100d14a8`:** Provável constante `2 * PI`.
*   **`FUN_100772c4` / `FUN_10077374`:** Chamadas para funções matemáticas..
*   **Estrutura de Saída (`param_3`):** Parece ser uma estrutura onde:
    *   Offset 0: Tamanho total original.
    *   Offset 4: Contagem de fatores.
    *   Offset 8+: Lista de fatores inteiros.

## 4. Passo a Passo da Execução

1.  **Inicialização:** Configura ponteiros e variáveis locais. `local_8` assume o valor do tamanho (`param_1`).
2.  **Loop de Fatoração (Outer Loop):**
    *   A função itera através de uma lista de inteiros (provavelmente começando com 2) armazenada em `0x100f5c6c + 0x30`.
    *   Verifica se o número atual é divisível pelos inteiros da lista.
    *   Usa uma lógica estranha com `< 0x100f5cb0` e `iVar11 = iVar11 + 2` como *fallback* para continuar a busca por divisores (comportamento típico de tentar primos pré-calculados e depois ímpares sequenciais).
3.  **Divisão e Armazenamento:**
    *   Enquanto encontra divisores (`local_8 % iVar11 == 0`), armazena o fator no buffer de saída e divide o valor restante.
    *   Possui uma otimização específica para o fator **2**: se encontrado, rearranja elementos na lista (provavelmente para garantir que fatores 2 estejam agrupados ou priorizados, comum em algoritmos FFT "Butterfly").
4.  **Geração Final (Stage Generation):**
    *   Quando o número está completamente fatorado (`param_3 == 1` ou lógica equivalente detectar fim), a função preenche o cabeçalho da estrutura de saída com o tamanho original e a contagem.
    *   Chama uma sub-rotina de cálculo que percorre os fatores gerados.
5.  **Cálculo de Pré-processamento:**
    *   Itera sobre os fatores encontrados.
    *   Para cada fator, realiza loops aninhados para calcular ângulos ($2\pi k / N$).
    *   Chama `FUN_100772c4` (Cosseno?) e `FUN_10077374` (Seno?).
    *   Preenche o buffer `param_2` com valores trigonométricos (geração de tabelas de "Twiddle Factors" para FFT).

## 5. Pseudocódigo Limpo (Inferido)

```c
// Estrutura inferida para o buffer de fatores
typedef struct {
    int tamanho_original;
    int conta_fatores;
    int fatores[];
} FatoracaoFFT;

// Constantes globais inferidas
const int TABELA_PRIMOS[]; // Endereço base 0x100f5c6c + 0x30
const float DOIS_PI = 6.283185...;

void Fatorar_GerarTwiddleFactors(int tamanho_janela, float* buffer_amostras, float* out_fatoracao) {
    int valor_atual = tamanho_janela;
    int* ptr_fatores = out_fatoracao;
    
    // --- Passo 1: Fatoração ---
    while (valor_atual > 1) {
        int divisor = obter_proximo_primo_ou_impar(); // Lógica complexa com iVar11
        
        // Tenta dividir repetidamente pelo mesmo fator
        while (valor_atual % divisor == 0) {
            valor_atual /= divisor;
            ptr_fatores[++contador] = divisor; // Armazena fator
            
            // Otimização especial para fator 2
            if (divisor == 2 && contador > 1) {
                rearranjar_fatores(ptr_fatoracao); // Lógica observada no código
            }
        }
    }

    // Preenche cabeçalho
    out_fatoracao->tamanho_original = tamanho_janela;
    out_fatoracao->conta_fatores = contador;

    // --- Passo 2: Geração de Twiddle Factors (Seno/Cosseno) ---
    if (contador > 0) {
        float fator_escala = DOIS_PI / (float)tamanho_janela;
        int stride = 1;
        
        for (int i = 0; i < contador; i++) {
            int fator = out_fatoracao->fatores[i];
            int tamanho_bloco = tamanho_janela / (stride * fator);
            
            // Loops de cálculo trigonométrico
            for (int grupo = 0; grupo < fator - 1; grupo++) {
                int k = grupo * stride;
                float angulo_base = k * fator_escala;
                
                // Preenche buffer_amostras (ou tabela auxiliar)
                buffer_amostras[...] = Cos(angulo_base); // FUN_100772c4
                buffer_amostras[...] = Sin(angulo_base); // FUN_10077374
            }
            
            stride *= fator;
        }
    }
}
```

## 6. Inferências e Observações
*   **Natureza do Código:** A manipulação bitwise e os loops de divisão sugerem uma implementação altamente otimizada de uma "Butterfly FFT" ou rotina de reamostragem.
*   **Gambiarra de Compilação (`do...while(true)`):** A estrutura de fluxo de controle complexa (loops aninhados com `goto` lógicos implícitos) é típica de código descompilado onde o compilador otimizou saltos ou onde o programador original usou `goto` para simular um gerador.
*   **Funções Matemáticas:** É altamente provável que `FUN_100772c4` e `FUN_10077374` sejam implementações manuais de seno e cosseno para evitar overhead de chamadas de biblioteca padrão, comum em engines de jogo antigas para performance.
*   **Offset/Overlap:** O aviso do Ghidra sobre `_` indica que esta função está bagunçando símbolos globais estáticos, o que reforça a manipulação direta de memória de dados constante (`.rdata`) ou otimizações agressivas.