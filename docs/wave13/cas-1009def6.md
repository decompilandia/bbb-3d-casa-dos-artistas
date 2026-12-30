# Relatório da função `FUN_1009def6` (Blitz3D / BBB3D)

## Nome provável

**Inferência:** `CriarSuperficieOuBuffer` / `CreateSurfaceOrBuffer` — helper interno de criação de superfície/buffers de vértices e índices para malha.

A função seleciona um backend (hardware/software), prepara contagens/dados, cria dois buffers internos (`iVar1`, `iVar2`) e finaliza a criação conforme flags. O retorno é um handle inteiro, provavelmente o buffer principal criado.

## Assinatura observada

```c
int FUN_1009def6(
    int    param_1,   // provável malha/objeto pai ou contexto
    uint   param_2,   // flags (bit 0x400 = modo de atualização/fornecimento externo, inferência)
    void*  param_3,   // entrada/contagem relacionada a vértices
    int    param_4,   // entrada/contagem relacionada a triângulos
    void*  param_5,   // dados/ponteiro de vértices
    int    param_6,   // dados/ponteiro de índices/triângulos
    int    param_7,   // formato/dispositivo; se 0 usa global padrão
    int    param_8    // flag dinâmico (inferência)
);
```

## Passo a passo

1. Inicializa tratamento de exceções (`ExceptionList` / SEH).
2. Se o backend global `DAT_101333c0 == 0`, tenta inicializar:
   - hardware: `DAT_1010016c(0, 0, 1, &DAT_10101640, 0x100, 0)`; se sucesso, `DAT_101333c0 = 1`;
   - senão software: `DAT_10100168(0, 0, 1, &DAT_1012b9e8, 0x100, 0)`; se sucesso, `DAT_101333c0 = 2`;
   - se ambos falharem, retorna `0`.
3. Se `param_4 > 0`, transforma `param_4` via `FUN_1009e4b6(param_4, param_3)`.
4. Se backend for software (`DAT_101333c0 == 2`), delega tudo para `DAT_10100168(param_1, param_2, param_3, param_4, param_5, param_6)` e retorna seu resultado.
5. Se backend for hardware (`DAT_101333c0 == 1`):
   - Se `param_7 == 0`, usa `param_7 = DAT_101333b8`.
   - Cria o primeiro buffer:
     ```c
     iVar1 = DAT_101000f4(0, 0, param_4, param_3,
                           (param_8 != 0) ? 9 : 1,
                           param_7);
     ```
   - Se `iVar1 == 0`, retorna `0`.
   - Chama `FUN_100a7530()` em escopo protegido.
   - Cria o segundo buffer:
     ```c
     iVar2 = DAT_101000f4(iVar1, &iStack_54, param_4, param_3, 1, param_7);
     ```
   - Se `iVar2 == 0`, retorna `0`.
   - Chama `DAT_1010016c(0, 0, iVar1, &iStack_54, param_2, param_1)`; se falhar, retorna `0`.
6. Ramificação conforme `param_2 & 0x400`:
   - **Sem o bit 0x400:**
     - Chama `FUN_100a7530()`.
     - Chama `DAT_1010016c(param_1, param_2, &iStack_54, iVar1, &iStack_84, iVar2)`; se falhar, retorna `0`.
     - Se `param_6 == 0`, zera `param_5` e `param_6`.
     - Finaliza com:
       ```c
       iVar1 = DAT_10100140(param_7, 0x220, &iStack_84, iVar2,
                            param_5, param_6, 0, 0);
       ```
     - Se `iVar1 != 0`, retorna `iVar2`.
   - **Com o bit 0x400:**
     - Se `param_6 == 0`, retorna `iVar2`.
     - Se `param_6 < iVar2`, retorna `0`.
     - Chama `DAT_1010016c(param_1, param_2, &iStack_54, iVar1, param_5, param_6)`; se sucesso, retorna `iVar2`.
7. Em caso de falha em qualquer etapa, retorna `0`.
8. Restaura `ExceptionList` antes de retornar.

## Globais e estruturas

| Símbolo | Papel inferido |
|---|---|
| `DAT_101333c0` | Estado do backend: `0` não inicializado, `1` hardware, `2` software. |
| `DAT_101333b8` | Formato/dispositivo padrão usado quando `param_7 == 0`. |
| `DAT_10101640` | Objeto global de saída na inicialização do backend hardware. |
| `DAT_1012b9e8` | Objeto global de saída na inicialização do backend software. |
| `DAT_1010016c` | Ponteiro de função do backend hardware/principal. |
| `DAT_10100168` | Ponteiro de função do backend software. |
| `DAT_101000f4` | Ponteiro de função de criação de buffer/superfície interna. |
| `DAT_10100140` | Ponteiro de função de finalização/cópia, chamada com constante `0x220`. |
| `FUN_1009e4b6` | Auxiliar de preparação/conversão de dados quando `param_4 > 0`. |
| `FUN_100a7530` | Auxiliar de escopo/proteção ou lock/unlock, chamado em blocos protegidos. |

**Offsets de estrutura:** não foram recuperados de forma confiável no decompilado. A função usa apenas slots de pilha (`iStack_*`, `uStack_*`, `puStack_*`) e variáveis locais; não há acesso explícito a campos de estrutura com offset nomeado.

## Chamadas importantes

- `DAT_1010016c` — criação/inicialização/finalização no caminho hardware.
- `DAT_10100168` — caminho software e delegação completa.
- `DAT_101000f4` — criação de dois buffers internos (`iVar1`, `iVar2`).
- `DAT_10100140` — finalização com constante `0x220` (possível FVF/formato ou tamanho de bloco, inferência).
- `FUN_1009e4b6` — preparação condicional de `param_4`.
- `FUN_100a7530` — chamada em escopos protegidos.
- Verificações de pilha/canário e restauração de `ExceptionList` são artefatos de compilação/SEH, não lógica de negócio.

## Pseudocódigo limpo

```c
int CriarSuperficieOuBuffer(int param_1, uint param_2, void* param_3, int param_4,
                            void* param_5, int param_6, int param_7, int param_8)
{
    // Inicialização do backend, se necessário
    if (g_backend == 0) {
        if (backend_hw_create(0, 0, 1, &g_obj_hw, 0x100, 0)) {
            g_backend = 1; // hardware
        } else if (backend_sw_create(0, 0, 1, &g_obj_sw, 0x100, 0)) {
            g_backend = 2; // software
        } else {
            return 0;
        }
    }

    if (param_4 > 0) {
        param_4 = preparar_dados(param_4, param_3);
    }

    if (g_backend == 2) {
        return backend_sw_create(param_1, param_2, param_3, param_4, param_5, param_6);
    }

    if (g_backend != 1) {
        return 0;
    }

    if (param_7 == 0) {
        param_7 = g_default_format;
    }

    int buf_indice = backend_buf_create(0, 0, param_4, param_3,
                                        (param_8 != 0) ? 9 : 1,
                                        param_7);
    if (!buf_indice) {
        return 0;
    }

    escopo_protegido_1();
    int buf_principal = backend_buf_create(buf_indice, &handle_local, param_4, param_3, 1, param_7);
    if (!buf_principal) {
        return 0;
    }

    if (!backend_hw_create(0, 0, buf_indice, &handle_local, param_2, param_1)) {
        return 0;
    }

    if ((param_2 & 0x400) == 0) {
        escopo_protegido_2();

        if (!backend_hw_create(param_1, param_2, &handle_local, buf_indice,
                              &handle_saida, buf_principal)) {
            return 0;
        }

        if (param_6 == 0) {
            param_5 = 0;
            param_6 = 0;
        }

        int resultado_final = backend_final(param_7, 0x220, &handle_saida, buf_principal,
                                           param_5, param_6, 0, 0);
        if (resultado_final != 0) {
            return buf_principal;
        }
    } else {
        if (param_6 == 0) {
            return buf_principal;
        }
        if (param_6 < buf_principal) {
            return 0;
        }

        if (backend_hw_create(param_1, param_2, &handle_local, buf_indice,
                             param_5, param_6)) {
            return buf_principal;
        }
    }

    return 0;
}
```

**Observação:** a ordem exata dos argumentos nas chamadas manuais de pilha (`backend_hw_create`, `backend_buf_create`) é uma inferência baseada nos slots decompilados; os nomes de backend e buffers também são inferências, pois o binário não expõe nomes semânticos.