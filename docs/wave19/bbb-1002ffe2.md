# Relatório de Análise de Função Descompilada

## Identificação
*   **Nome Provável:** `CreateImageFromCanvas` ou `LoadBlockImage`
*   **Fonte:** Jogo BBB3D / Casa dos Artistas (Motor Blitz3D).
*   **Endereço:** `0x1002ffe2`.

## Parâmetros
1.  `param_1` (int): Ponteiro para uma estrutura de objeto (possivelmente fonte de dados ou dispositivo gráfico).
    *   `+0x04`: Ponteiro para string (Nome do arquivo/recurso).
    *   `+0x08`: Ponteiro para dados adicionais.
2.  `param_2` (uint): **Flags de controle (Máscara de bits)**.
    *   `& 2`: Modo 1 (Preenhimento/operação específica).
    *   `& 4`: Modo 2 (Aplicar máscara de cor).
    *   `& 0x1000`: Flag de redimensionamento.
3.  `param_3` (undefined4*): Ponteiro para array de parâmetros extras.
    *   `param_3[3]`: Usado como fator de redimensionamento se a flag `0x1000` estiver ativa.

## Passo a Passo da Execução
1.  **Inicialização de Fonte**: Chama `FUN_100b354b(0)` para definir o dispositivo/contexto padrão.
2.  **Obtenção de Recurso**: Tenta carregar ou encontrar um recurso gráfico usando o nome em `param_1+4`.
3.  **Tratamento de Erro de Carregamento**: Se o recurso não for encontrado (`iVar3 == -1`):
    *   Busca um recurso padrão (`DAT_100dec48`). Se falhar, retorna 0.
    *   Cria uma estrutura temporária para carregar este recurso padrão.
4.  **Seleção de Objeto**: Seleciona o objeto carregado no contexto atual.
5.  **Validação de Superfície**: Obtém a superfície gráfica. Verifica se é válida e se tem propriedades específicas (_checks em `FUN_100b2d3c` e `FUN_100b2c4a`).
6.  **Extração de Propriedades**: Lê Dimensões (Largura `iVar5`, Altura `iVar6`), Pitch (`local_c`) e Ponteiro de Pixels (`iVar3`) da superfície.
7.  **Criação de Buffer de Destino**: Chama `FUN_100301c5` para alocar uma nova imagem/estrutura com base nas dimensões extraídas.
8.  **Processamento de Pixels (Condicionais)**:
    *   Se **Flag 2 não definida**: Executa um loop duplo para preencher a imagem com bytes `0xFF` (provavelmente limpeza ou inicialização de canal alfa/máscara).
    *   Se **Flag 4 definida**: Aplica uma máscara de cor invertendo bits de `param_2` (`FUN_100302f3`).
    *   Caso contrário: Executa operação padrão `FUN_10030250`.
9.  **Redimensionamento (Opcional)**: Se a flag `0x1000` está ativa, ajusta dimensões (`local_14`, `local_10`) via `FUN_1002fee6`.
10. **Transferência Final**: Copia os dados processados para a imagem final (`FUN_1002fc12`).
11. **Liberação de Recursos**: Libera a superfície temporária e retorna o ponteiro da imagem criada.

## Globais e Estruturas Inferidas
*   **`DAT_100dec48`**: String global contendo nome de recurso padrão (fallback).
*   **Estrutura de Superfície (inferida nos offsets)**:
    *   `+0x00`: Metadados.
    *   Offset inferido via `FUN_100b2d10`: **Largura**.
    *   Offset inferido via `FUN_100b2d26`: **Altura**.
    *   Offset inferido via `FUN_100b2d7f`: **Pitch** (Bytes por linha).
    *   Offset inferido via `FUN_100b2dad`: **Ponteiro de Memória de Vídeo (Pixels)**.

## Chamadas Importantes
*   `FUN_100b4000`: Carrega recurso.
*   `FUN_100b39e7`: Seleciona objeto gráfico.
*   `FUN_100301c5`: Cria nova instância de imagem (Construtor).
*   `FUN_1002fc12`: Operação de cópia de bits (BitBlt/Transform).

## Pseudocódigo Limpo

```c
int CriarImagem(int fonte, uint flags, int* params) {
    // Inicialização e carregamento
    char* nome = fonte->nome_ptr ? fonte->nome_ptr : &NOME_PADRAO;
    int superficie = CarregarRecurso(nome);

    if (superficie == -1) {
        // Tenta carregar fallback
        superficie = CarregarRecursoFallback();
        if (!superficie) return 0;
    }

    superficie = SelecionarObjeto(superficie);
    if (!superficie) return 0;

    // Verifica flags e propriedades
    bool tem_mascara = VerificarPropriedades(superficie);
    
    // Obtém dimensões e ponteiro
    int largura = ObterLargura(superficie);
    int altura = ObterAltura(superficie);
    int pitch = ObterPitch(superficie);
    char* pixels = ObterBufferPixels(superficie);

    // Cria estrutura de destino
    Image* img = CriarEstruturaImagem(largura, altura, pitch, pixels, params);
    
    if (img == NULL) {
        superficie = 0;
    } else {
        // Lógica de preenchimento baseada em flags
        if (!(flags & 2)) {
            // Limpeza/Inicialização com 0xFF
            for (int y = 0; y < altura; y++) {
                for (int x = 0; x < largura; x++) {
                    pixels[x + y*pitch + 3] = 0xFF; // Inferência: Canal Alfa ou Máscara
                }
            }
        } else if (!(flags & 4)) {
            if (!tem_mascara) {
                AplicarMascara(img, ~flags);
            }
        } else {
            ProcessarPadrao(img);
        }

        // Tratamento de redimensionamento
        int final_largura = largura;
        int final_altura = altura;
        
        if (flags & 0x1000) {
            CalcularRedimensao(&final_largura, &final_altura, params[3]);
        }

        // Copia dados para a imagem final
        int img_final = PrepararDestino(largura, altura, flags, params);
        if (img_final) {
            Blit(img_final, 0, 0, final_largura, final_altura, img, 0, altura-1, largura, -altura);
        }
        
        LiberarImagem(img);
    }

    LiberarSuperficie(superficie);
    return img_final; // Retorna handle/objeto da imagem criada
}
```