# Relatório de função decompilada

## Nome provável
`InicializarModoGrafico` / `CriarDispositivoGrafico` *(inferência)*

Função de inicialização/seleção de backend gráfico. Ela detecta e cacheia um backend disponível, depois delega a criação/configuração do modo gráfico para esse backend.

## Assinatura
```c
uint FUN_100aa04f(uint param_1, uint param_2, uint param_3, int param_4, int param_5);
```

Retorno: `0` em falha; valor não-zero em sucesso *(inferência: handle/resultado do backend)*.

## Parâmetros (inferidos)
| Parâmetro | Uso observado | Semântica provável |
|---|---|---|
| `param_1` | Passado ao backend primário/secundário como 1º argumento; usado em `backend(param1, param2, ...)` | Largura ou identificador principal do modo *(inferência)* |
| `param_2` | Passado como 2º argumento | Altura ou parâmetro complementar *(inferência)* |
| `param_3` | Passado no caminho primário; no secundário pode ser zerado se `param_4 == 0` | Profundidade/bpp, modo ou parâmetro de configuração *(inferência)* |
| `param_4` | Passado no caminho primário; controla zeragem de `param_3`/`param_4` no secundário | Modo/flags de exibição *(inferência)* |
| `param_5` | Se `0`, recebe `DAT_101333b8`; passado a `DAT_101000f4` | Handle de janela/superfície de destino *(inferência)* |

## Globais / estruturas relevantes
| Símbodo | Tipo provável | Significado |
|---|---|---|
| `DAT_101336b0` | `int` estático | Cache do backend selecionado: `0`=não inicializado, `1`=primário, `2`=secundário |
| `DAT_101333b8` | `void*` / handle | Objeto/janela padrão usado quando `param_5 == 0` |
| `DAT_1010022c` | ponteiro de função | Backend primário |
| `DAT_101001f8` | ponteiro de função | Backend secundário / fallback |
| `DAT_101000f4` | ponteiro de função | Operação final no caminho secundário, possivelmente blit/transferência/apresentação |
| `FUN_100a7530` | função auxiliar | Preparação adicional usada apenas no caminho secundário |
| `ExceptionList`, `puStack_*` | SEH | Moldura padrão de tratamento de exceções; não é lógica central |

Observação: não há estrutura confirmada além de variáveis locais de pilha (`uStack_44`, `uStack_40`, `uStack_3c`, `iStack_38`) usadas como argumentos empilhados para chamadas indiretas.

## Passo a passo
1. Instala frame SEH padrão.
2. Se `DAT_101336b0 == 0`, detecta backend:
   - Tenta backend primário `DAT_1010022c(0, 1, 0, 0)` *(ordem inferida pela pilha)*.
   - Se retornar não-zero, define `DAT_101336b0 = 1`.
   - Caso contrário, tenta backend secundário `DAT_101001f8(0, 1, 0, 0)`.
   - Se retornar não-zero, define `DAT_101336b0 = 2`.
   - Se ambos falharem, restaura SEH e retorna `0`.
3. Se backend selecionado for `1`:
   - Chama `DAT_1010022c(param_1, param_2, param_3, param_4)`.
   - Retorna seu resultado.
4. Se backend selecionado for `2`:
   - Se `param_5 == 0`, usa `param_5 = DAT_101333b8`.
   - Chama `DAT_101001f8(param_1, param_2, 0, 0)`.
   - Se falhar, retorna `0`.
   - Chama `FUN_100a7530()`.
   - Chama novamente `DAT_101001f8(param_1, param_2, &uStack_44, resultado_anterior)`.
   - Se falhar, retorna `0`.
   - Se `param_4 == 0`, força `param_4 = 0` e `param_3 = 0`.
   - Retorna `DAT_101000f4(param_5, 1, &uStack_44, -1, param_3, param_4)`.
5. Se o backend não for `1` nem `2`, restaura SEH e retorna `0`.

Observação: a condição `&stack0x00000000 != (undefined1 *)0x44` parece artefato do decompilador; na reconstrução foi tratada como sempre verdadeira.

## Chamadas importantes
- `DAT_1010022c`: detecção e caminho principal do backend primário.
- `DAT_101001f8`: detecção e caminho secundário/fallback.
- `FUN_100a7530`: preparação auxiliar no caminho secundário.
- `DAT_101000f4`: operação final no caminho secundário.
- Frame SEH: `ExceptionList`, `LAB_100a119c`, `DAT_10102370`.

## Pseudocódigo limpo
```c
uint InicializarModoGrafico(uint param_1, uint param_2, uint param_3,
                          int param_4, int param_5)
{
    static int backend_selecionado = 0; // DAT_101336b0

    // Detecta backend na primeira chamada
    if (backend_selecionado == 0) {
        if (DAT_1010022c(0, 1, 0, 0) != 0) {
            backend_selecionado = 1;
        } else if (DAT_101001f8(0, 1, 0, 0) != 0) {
            backend_selecionado = 2;
        } else {
            return 0;
        }
    }

    // Backend primário
    if (backend_selecionado == 1) {
        return DAT_1010022c(param_1, param_2, param_3, param_4);
    }

    // Backend secundário
    if (backend_selecionado == 2) {
        uint resultado;
        void *estado_local; // uStack_44 e adjacentes

        if (param_5 == 0) {
            param_5 = DAT_101333b8; // handle/objeto padrão
        }

        resultado = DAT_101001f8(param_1, param_2, 0, 0);
        if (resultado == 0) {
            return 0;
        }

        FUN_100a7530();

        resultado = DAT_101001f8(param_1, param_2, &estado_local, resultado);
        if (resultado == 0) {
            return 0;
        }

        if (param_4 == 0) {
            param_4 = 0;
            param_3 = 0;
        }

        return DAT_101000f4(param_5, 1, &estado_local, -1, param_3, param_4);
    }

    return 0;
}
```