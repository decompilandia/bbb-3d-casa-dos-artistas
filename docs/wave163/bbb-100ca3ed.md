# Relatório de Análise: Função `_rand`

## 1. Identificação
- **Nome Provável:** `_rand` (Gerador de Números Pseudo-Aleatórios - LCG)
- **Endereço:** Não especificado (Função de Biblioteca / CRT)
- **Convenção de Chamada:** `__cdecl`
- **Contexto:** Implementação customizada do `rand()` do Microsoft Visual C++ Runtime (observado em VS 2003/2005/2008), utilizada no motor Blitz3D (BBB3D/Casa dos Artistas).

## 2. Assinatura e Parâmetros
```c
int _rand(void);
```
- **Parâmetros:** Nenhum.
- **Retorno:** `int` (valor pseudo-aleatório entre 0 e 32767 / `0x7FFF`).

## 3. Globais e Estruturas (Offsets)
A função acessa um estado global (seed) através de uma estrutura de dados de thread-local storage (TLS) ou estado global do CRT, obtida via `FUN_1007b774`.

| Offset | Tipo | Descrição |
| :--- | :--- | :--- |
| `+0x14` | `uint32_t` | **Seed Atual** (Estado interno do gerador LCG). Armazena o valor de 32 bits usado para gerar o próximo número. |

> **Nota:** `FUN_1007b774` (inferência) retorna um ponteiro para a estrutura de estado do CRT (`_ptiddata` ou similar), onde o offset `0x14` corresponde ao campo `rand_seed` (ou `holdrand`).

## 4. Chamadas Importantes
| Endereço / Nome | Tipo | Descrição |
| :--- | :--- | :--- |
| `FUN_1007b774` | **Call** | Obtém ponteiro para a estrutura de dados de thread/estado global do CRT contendo a seed. |

## 5. Passo a Passo (Análise Lógica)
1.  **Obtenção do Estado:** Chama `FUN_1007b774()` para recuperar o endereço base da estrutura de controle do runtime (TLS/Global).
2.  **Carregamento da Seed:** Lê o valor de 32 bits armazenado no offset `+0x14` dessa estrutura (Seed atual).
3.  **Cálculo LCG (Linear Congruential Generator):** Aplica a fórmula clássica do MSVC CRT:
    `Nova_Seed = (Seed_Atual * 0x343FD) + 0x269EC3`
    - Multiplicador: `0x343FD` (214013 decimal)
    - Incremento: `0x269EC3` (2531011 decimal)
4.  **Atualização do Estado:** Armazena o resultado de 32 bits (`Nova_Seed`) de volta no offset `+0x14`.
5.  **Extração do Resultado:** Desloca a `Nova_Seed` 16 bits para a direita (`>> 0x10`) e aplica máscara `0x7FFF` (15 bits).
    - Isso descarta os 16 bits menos significativos (baixa qualidade) e o bit de sinal, retornando um inteiro positivo de 15 bits (0 a 32767).
6.  **Retorno:** Retorna o valor calculado em `EAX`.

## 6. Pseudocódigo Limpo
```c
// Estrutura inferida do estado do CRT (Thread Local Storage / Global)
struct CrtState {
    // ... outros campos ...
    uint32_t rand_seed; // Offset +0x14
    // ...
};

// Função auxiliar para obter estado da thread (inferência de FUN_1007b774)
CrtState* __cdecl GetCrtState(void);

int __cdecl _rand(void)
{
    CrtState* pState = GetCrtState();          // FUN_1007b774()
    uint32_t current_seed = pState->rand_seed; // *(int*)(pState + 0x14)

    // Algoritmo LCG Padrão MSVC (Visual C++ 6.0 - VS2008)
    // X_{n+1} = (214013 * X_n + 2531011) mod 2^32
    uint32_t next_seed = current_seed * 0x343FD + 0x269EC3;

    pState->rand_seed = next_seed;             // Atualiza estado global

    // Retorna bits 16-30 (15 bits de entropia)
    return (int)(next_seed >> 16) & 0x7FFF;
}
```

## 7. Observações Finais
- **Determinismo:** A sequência é totalmente determinística dada uma seed inicial (geralmente definida por `srand`).
- **Qualidade:** Este LCG específico é conhecido por ter baixa qualidade nos bits menos significativos (por isso o descarte dos 16 bits inferiores via `>> 16`).
- **Thread Safety:** O uso de `FUN_1007b774` sugere suporte a *thread-local storage* (cada thread tem sua própria seed), característico do CRT do Visual Studio.