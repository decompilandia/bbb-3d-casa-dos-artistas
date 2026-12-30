# Relatório de Análise de Função Descompilada

## Identificação
- **Nome Provável**: `ExecutarComando_ApresentarMidia` ou `ProcessarComandoGrafico`
- **Origem**: Motor Blitz3D (BBB3D/Casa dos Artistas)
- **Tipo**: Handler de Comando / Função de Apresentação

## Parâmetros (Inferidos)
A função utiliza convenção de chamada `stdcall` e acessa parâmetros via registrador de frame (`unaff_EBP`):
1.  **Parametro 1 (EBP+0xC)**: Ponteiro para estrutura de dados ou objeto de destino.
2.  **Parametro 2 (EBP+0x14)**: Dado secundário ou objeto fonte ( difícil precisar, usado em chamadas de procura).
3.  **Parametro 3 (EBP+0x1C)**: Ponteiro para estrutura de comando/requisição (`*Command`).
4.  **Parametro 4 (EBP+0x20)**: Ponteiro para variável de status/flags de saída (`uint *pFlags`).
5.  **Parametro 5 (EBP+0x24)**: Ponteiro para variável booleana de resultado (`bool *pResult`).
6.  **Parametro 6 (EBP+8)**: Ponteiro para estrutura de retorno de coordenadas/parâmetros (`Vector2 *pOut`).

## Variáveis Globais e Estruturas (Offsets)
-   **`ExceptionList`**: Variável global do sistema (FS:[0] no Windows), manipulada no prólogo/epílogo.
-   **`DAT_100d1424`**: Global provavelmente contendo uma string padrão (ex: "Default").
-   **`DAT_100d1420`**: Dado global constante usado em operações de string.
-   **Estrutura Comando (Offset +0xC)**:
    -   Campo flags (offset +0xC). Bit `0x4000` determina o modo de operação (Compilar VS Executar/Consulta).

## Passo a Passo da Execução

1.  **Inicialização**: Configura tratamento de exceções e inicializa o status de erro como `-1` (erro).
2.  **Verificação de Modo**: Lê o campo de flags na estrutura do comando (`+0xC`).
3.  **Ramificação**:
    -   Se o bit `0x4000` **NÃO** estiver definido (Modo Compilação/Busca):
        -   Reserva memória temporária.
        -   Chama rotina de procura (`FUN_1006b001` e `FUN_1007aab7`, inferido `SearchForAsset`).
        -   Atualiza o status de saída baseado no sucesso da busca (0=Sucesso, 1=Falha).
    -   Se o bit `0x4000` **ESTIVER** definido (Modo Execução/Apresentação):
        -   Executa uma série de operações de configuração de estado:
            -   `FUN_1006c01c` (Possível estouro de pilha ou reset de estado).
            -   Desabilita renderização/objetos (`FUN_10001fd7(0)`).
            -   Configura parâmetros de texto ou objeto gráfico (`FUN_10003280`).
            -   Habilita renderização (`FUN_10001fd7(1)`).
            -   Realiza operações de cópia ou seleção de objeto.
        -   Executa uma função final (`FUN_1006c0e0`, inferido `DrawText` ou `ApplyVisual`) passando coordenadas e texto.
        -   Armazena o resultado da execução.
4.  **Finalização**:
    -   Verifica se uma condição de retornou dados (`FUN_1006c2e3`).
    -   Atualiza flags de saída (`*puVar2`):
        -   Bit 0: Indica modificação.
        -   Bit 1: Indica erro (se status < 0).
    -   Preenche estrutura de retorno (`puVar7`) com os dados processados.

## Chamadas Importantes (Inferências)
-   `FUN_1006b001`: Provável função de busca ou compilação de recursos.
-   `FUN_10001fd7`: Alternância de estado (Enable/Disable) para objetos visuais.
-   `FUN_10003280`: Configuração de propriedade (ex: Cor da fonte, Alinhamento).
-   `FUN_1006c0e0`: Função crítica de "desenho" ou "aplicação" final.
-   `FUN_1007ab41`: Alocação temporária ou verificação de cans.

## Pseudocódigo Limpo

```c
void ProcessarComandoGrafico(void *pObjetoDest, void *pFonte, CommandStruct *pCmd, uint *pOutFlags, bool *pSuccess, void *pRetVal) {
    int status = -1;
    uint flags_cmd = pCmd->flags; // Offset +0xC

    // Modo 1: Busca/Compilação (Bit 0x4000 limpo)
    if ((flags_cmd & 0x4000) == 0) {
        void* temp_mem = AllocTemp();
        int search_result = SearchAsset(pObjetoDest, pFonte, flags_cmd);
        
        // Se encontrou algo
        if (search_result != 0) {
             // Se não houve erro crítico e resultado é válido
             int err = CheckError();
             if (err == 0 && search_result < 2) {
                 status = search_result; // 0 ou 1
             }
        }
    } 
    // Modo 2: Execução/Apresentação (Bit 0x4000 definido)
    else {
        // Prepara ambiente
        PrepareContext(pFonte); 
        GameObject_Disable(0);
        
        // Configura objeto de texto/mídia
        void* props = GetTextProperties();
        SetStringProperty(props, 0, GLOBAL_CONST_STR);
        
        GameObject_Enable(1);
        
        // Desenha ou aplica objeto final
        status = DrawObject(pObjetoDest, pFonte, 2, pCmd->text_ptr);
    }

    // Atualiza Flags de Retorno
    bool modified = CheckModification(pFonte);
    if (modified) {
        *pOutFlags |= 1;
    }

    if (status < 0) {
        *pOutFlags |= 2; // Flag de Erro
    } else {
        *pSuccess = (status != 0);
    }

    // Retorna coordenadas/valor calculado
    pRetVal->x = pObjetoDest;
    pRetVal->y = pFonte;
}
```