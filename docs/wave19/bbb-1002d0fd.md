# Relatório de Análise de Função Descompilada

## Identificação
- **Nome Provável**: `ControleAtualizarPicking` ou `ProcessarEntradaMouse`
- **Origem**: Jogo Blitz3D (BBB3D/Casa dos Artistas)
- **Compilador**: Provavelmente Delphi ou C++ com classes virtuais

## Parâmetros
- `param_1` (int): Ponteiro para a estrutura principal do objeto (instância de jogo/câmera).

## Passo a Passo da Execução
1.  **Throttle de Atualização**: Verifica-se um temporizador global (`DAT_100d1328`) contra um offset no objeto (`+0x61c`). Se o tempo decorrido for menor que 3 unidades, a função encerra para limitar a taxa de atualização.
2.  **Validação de Estado**: Verifica se o ponteiro de interface em `+0x614` é válido. Se inválido, limpa flags(`+0x60c`), reinicia estados (`FUN_1001fd54`, `FUN_1002d2c8`) e tenta obter o estado novamente. Se falhar, retorna.
3.  **Captura de Dados**: Chama método virtual offset `0x24` (provavelmente `GetState` ou `Poll`) para preencher uma estrutura local com dados de entrada (valores brutos de eixos e botões).
4.  **Normalização de Eixos**: Realiza cálculos de escala para cada eixo:
    - Calcula `((ValorLido - Offset) / Escala) * Constante - Constante`.
    - Mapeia entradas brutas para floats normalizados (provavelmente -1.0 a 1.0) nos membros `+0x04` a `+0x20` do objeto.
    - Envolve cálculos para Eixos X, Y, Z, Rotação, Pitch, Yaw e Roll.
5.  **Tratamento de Botões**:
    - Verifica a máscara de botões (`local_3c`). Se for `0xFFFF`, define valor especial (`-1.0`).
    - Caso contrário, converte a máscara para float via `FUN_1007740e` e armazena em `+0x24`.
6.  **Loop de Pós-Processamento**: Itera de 1 a 31 chamando `FUN_1002d9b4` para processar dados auxiliares (buffer `abStack_2d`), possivelmente mapeando botões adicionais ou força de vibração.

## Estruturas e Globais Inferidas

### Estrutura do Objeto (`param_1`)
| Offset | Tipo | Nome Inferido | Descrição |
| :--- | :--- | :--- | :--- |
| `+0x04` | float | `AxisX` ou `PosDeltaX` | Eixo normalizado. |
| `+0x08` | float | `AxisY` | Eixo normalizado. |
| `+0x0C` | float | `AxisZ` | Eixo normalizado. |
| `+0x10` | float | `RotX` / `Pitch` | Rotação normalizada. |
| `+0x14` | float | `RotY` / `Yaw` | Rotação normalizada. |
| `+0x18` | float | `RotZ` / `Roll` | Rotação normalizada. |
| `+0x1C` | float | `ExtraAxis1` | Eixo adicional. |
| `+0x20` | float | `ExtraAxis2` | Eixo adicional. |
| `+0x24` | float | `Buttons` | Estado dos botões. |
| `+0x60C` | int/byte | `EstadoConexao` | Flag de estado (limpo se inválido). |
| `+0x614` | ptr | `InterfacePtr` | Ponteiro para objeto de dispositivo. |
| `+0x61C` | int | `LastUpdateTime` | Timestamp da última atualização. |
| `+0x620` a `+0x66C` | int | `AxisCalibration` / `Offsets` | Dados de calibração dos eixos. |

### Estrutura Local (`Stack`)
| Offset Local | Nome Inferido | Descrição |
| :--- | :--- | :--- |
| `local_5c` | `RawX` | Leitura bruta do eixo X. |
| `local_58` | `RawY` | Leitura bruta do eixo Y. |
| `local_54` | `RawZ` | Leitura bruta do eixo Z. |
| `local_3c` | `ButtonsMask` | Máscara de bits dos botões. |

### Globais
- `DAT_100d1328`: Ponteiro para função `GetTickCount` ou similar.
- `_DAT_100d14b4` / `_DAT_100d14a8`: Constantes de escala (float), provavelmente `2.0` e `1.0`.

## Chamadas Importantes
- `(**(code **)(... + 100))(...)`: Chamada virtual offset 100 da interface (Método `Release` ou `Reset`?).
- `(**(code **)(... + 0x24))(...)`: Chamada virtual offset 36 (`GetDeviceState` / `Poll`).
- `FUN_1001fd54()`: `ClearInputState` (Limpeza de estado).
- `FUN_1002d2c8()`: `ReacquireInput` (Reaquisição de dispositivo).
- `FUN_1007740e()`: `ConvertMaskToFloat` (Utilitário de conversão).

## Pseudocódigo Limpo

```c
void AtualizarDispositivoEntrada(ObjetoEntrada* this_ptr) {
    int tempo_atual = GetTickCount();
    
    // Throttle: Atualiza no máximo a cada 3 ticks
    if (tempo_atual - this_ptr->ultimo_update < 3) return;

    // Verifica conexão do dispositivo
    int status = this_ptr->interface->vetor_metodos[25](this_ptr->interface);
    
    if (status < 0) {
        this_ptr->conexao_ativa = 0;
        LimparEstado();
        ReconectarDispositivo();
        
        status = this_ptr->interface->vetor_metodos[25](this_ptr->interface);
        if (status < 0) return; // Falha crítica
    }

    this_ptr->ultimo_update = tempo_atual;

    // Coleta dados brutos
    EntradaBruta dados_brutos;
    status = this_ptr->interface->vetor_metodos[9](this_ptr->interface, 0x50, &dados_brutos);

    if (status >= 0) {
        // Normalização dos Eixos (Lógica: (Bruto - Offset) / Escala * 2.0 - 1.0)
        this_ptr->eixo_x = NormalizarEixo(dados_brutos.x, this_ptr->offset_x, this_ptr->escala_x);
        this_ptr->eixo_y = NormalizarEixo(dados_brutos.y, this_ptr->offset_y, this_ptr->escala_y);
        this_ptr->eixo_z = NormalizarEixo(dados_brutos.z, this_ptr->offset_z, this_ptr->escala_z);
        
        this_ptr->pitch    = NormalizarEixo(dados_brutos.rot_x, this_ptr->off_rot_x, this_ptr->esc_rot_x);
        this_ptr->yaw      = NormalizarEixo(dados_brutos.rot_y, this_ptr->off_rot_y, this_ptr->esc_rot_y);
        this_ptr->roll     = NormalizarEixo(dados_brutos.extra, this_ptr->off_extra, this_ptr->esc_extra);
        
        // Mapeamentos adicionais inferidos
        this_ptr->axis_unk1 = NormalizarEixo(dados_brutos.unk1, ...);
        this_ptr->axis_unk2 = NormalizarEixo(dados_brutos.unk2, ...);

        // Processamento de Botões
        if ((dados_brutos.botoes & 0xFFFF) == 0xFFFF) {
            this_ptr->botoes_float = -1.0f;
        } else {
            this_ptr->botoes_float = ConverterIntParaFloat(dados_brutos.botoes);
        }

        // Pós-processamento (0x1F iterações)
        for (int i = 1; i < 32; i++) {
            ProcessarBitAuxiliar(i, dados_brutos.buffer_extra[i] >> 7);
        }
    }
}
```