# Relatório de Análise de Função Descompilada

### 1. Identificação
*   **Nome Provável:** `CopiarEAlternarTiles` ou `ProcessarMapaTiles`.
*   **Contexto:** Motor gráfico Blitz3D (Casa dos Artistas/BBB3D).
*   **Objetivo:** Atualiza uma estrutura de mapa de tiles, alternando o estado visual de um tile específico (animação/mudança de estado) e copiando dados de pixels para uma estrutura de destino.

### 2. Parâmetros
*   `param_1` (`void*`): **Ponteiro Global do Motor**. Estrutura raiz que contém o Array de Estados dos Tiles (offset `0x3654`) e o Buffer de Pixels dos Tiles (offset `0x4880`).
*   `param_2` (`int`/ptr): **Buffer de Destino**. Buffer linear para onde os pixels dos tiles são desenhados/processados. Incrementos sugerem stride de `0x48` (72 bytes) por bloco.
*   `param_3` (`undefined4*`): **Buffer de Saída**. Array de destino final para os dados processados.
*   `param_4` (`int`): **Índice do Tile**. Identificador do tile a ser processado.
*   `param_5` (`int`/ptr): **Estrutura de Configuração/Entidade**. Contém flags e dimensões (largura em `+0x40`).

### 3. Passo a Passo
1.  **Cálculo de Endereçamento:**
    *   Acessa um array de índices na posição global `param_1 + 0x3654` usando `param_4`.
    *   Calcula o endereço físico do tile no buffer de pixels (`Data1`) e de seu par alternativo (`Data2`), baseado no estado atual (0 ou 1).
2.  **Troca de Estado (Swap):**
    *   Atualiza o índice do estado: `estado = 1 - estado`. Isso permite alternar entre dois conjuntos de dados para o mesmo tile (ex: animação).
3.  **Processamento Condicional (Flags):**
    *   Verifica `param_5 + 0x14`. Se ativado, executa uma chamada inicial (`FUN_100ed0b0`) para processar cabeçalhos ou extremidades, incrementando ponteiros.
4.  **Loop Principal de Renderização:**
    *   Verifica `param_5 + 0x10` para determinar o modo de renderização (`iVar3 == 2` ou outros).
    *   Laço `do...while` controlado por `param_5 + 0x40` (Largura/Contagem).
    *   Dentro do laço, chama funções de desenho (`FUN_100ed0b0` ou `FUN_100ed680`) passando:
        *   Buffer destino (`param_2`).
        *   Ponteiros de origem (Tile Atual/Alternado).
        *   Tabelas de lookup/constantes globais (`DAT_...`).
        *   Buffer de saída (`param_3`).
5.  **Preenchimento/Alinhamento:**
    *   Se `iVar1 < 0x20` (32), preenche o restante do buffer com zeros e valores do tile, garantindo que a estrutura tenha tamanho fixo (padding).

### 4. Globais e Estruturas (Offsets Inferidos)
*   **Estrutura Global (param_1):**
    *   `+0x3654`: Array de Estados dos Tiles (int[]). Define qual "frame" ou variação está ativa.
    *   `+0x4880`: Banco de Dados de Pixels dos Tiles (.Buffer grande).
    *   *Cálculo do Tile:* `(Indice + Estado * 2) * 0x900`. Isso sugere que cada tile ocupa `0x900` bytes ou um múltiplo, e possui 2 variações.
*   **Estrutura de Configuração (param_5):**
    *   `+0x10`: Modo de Renderização (int). Afeta escolha da função de desenho.
    *   `+0x14`: Flag de Inicialização (bool). Define se existe pré-processamento.
    *   `+0x40`: Dimensão/Contagem (int). Define iterações do loop principal.
*   **Constantes Globais:**
    *   `DAT_1014861c`, `DAT_101547b4`: Tabelas de lookup para conversão de cor ou máscaras.
    *   `DAT_1014873c`, `DAT_101548d4`: Usadas no modo de renderização 2.

### 5. Chamadas Importantes
*   `FUN_100ed0b0`: Função de cópia mista/blend. Usada para renderizar linhas de tiles em modos padrão.
*   `FUN_100ed680`: Função de cópia alternativa. Usada especificamente quando o modo é `2`.

### 6. Pseudocódigo Limpo
```c
void ProcessarTileAnimado(void* motor_global, BYTE* buffer_destino, DWORD* buffer_saida, int id_tile, Config* cfg) {
    
    // 1. Acesso ao Estado do Tile
    int* array_estados = (int*)((int)motor_global + 0x3654);
    int estado_atual = array_estados[id_tile];
    
    // 2. Cálculo de Ponteiros de Dados (Origem e Alternativo)
    // Tamanho do bloco inferido: 0x900 bytes
    BYTE* ptr_tile_ativo = (BYTE*)((id_tile + estado_atual * 2) * 0x900 + 0x4880 + (int)motor_global);
    
    // 3. Troca de Estado (Alternância)
    int novo_estado = 1 - estado_atual;
    array_estados[id_tile] = novo_estado;
    
    BYTE* ptr_tile_alt = (BYTE*)((id_tile + novo_estado * 2) * 0x900 + 0x4880 + (int)motor_global);
    
    int i = 0;
    DWORD* ptr_out = buffer_saida;
    
    // 4. Pré-processamento (se cfg->flag_init != 0)
    if (cfg->flag_init != 0) {
        i = 2;
        DesenharLinha(buffer_destino, ptr_tile_ativo, ptr_tile_alt, TABELA_MASCARA_A, buffer_saida);
        DesenharLinha(buffer_destino + 72, ptr_tile_ativo + 0x12, ptr_tile_alt + 0x12, TABELA_MASCARA_B, buffer_saida + 1);
        
        // Avança ponteiros
        ptr_tile_ativo += 0x24;
        ptr_tile_alt += 0x24;
        ptr_out += 2;
    }
    
    // 5. Loop Principal de Renderização (Quantidade definida em cfg->largura_count)
    if (cfg->modo_render == 2) {
        for (; i < cfg->largura_count; i += 2) {
            DesenharModoEspecial(buffer_destino + (i * 72), ptr_tile_ativo, ptr_tile_alt, TABELA_ESPEC_A, ptr_out);
            DesenharModoEspecial(buffer_destino + ((i+1) * 72), ptr_tile_ativo + 0x12, ptr_tile_alt + 0x12, TABELA_ESPEC_B, ptr_out + 1);
            // Avança ponteiros internos...
        }
    } else {
        // Modo padrão usa DesenharLinha com offset de tabela baseado no modo
        for (; i < cfg->largura_count; i += 2) {
            DesenharLinha(buffer_destino + (i * 72), ptr_tile_ativo, ptr_tile_alt, TABELA_PADRAO_A + cfg->modo_render, ptr_out);
            // ...
        }
    }

    // 6. Preenchimento Final (Padding até 32)
    // Garante que a estrutura de saída tenha tamanho fixo, limpando o restante.
    if (i < 32) {
        for (int j = i; j < 32; j++) {
             // Copia dados restantes e zera o buffer alternativo correspondente
             memcpy_e_zerar(ptr_out, ptr_tile_ativo, ptr_tile_alt);
        }
    }
}
```