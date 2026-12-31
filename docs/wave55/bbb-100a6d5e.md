# Relatório de tradução — `FUN_100a6d5e`

## Nome provável (inferência)
`LiberarBuffersCOMDaEntidade` / `ReleaseEntityBuffers` — rotina que libera recursos COM associados a uma estrutura de entidade/objeto gráfico.

## Parâmetros
- `param_1`: ponteiro para a estrutura principal do objeto/entidade (inferência).

## Retorno
- `1` em caso de sucesso (constante retornada ao final).

## Passo a passo
1. Se o flag global `DAT_1011e39c` for diferente de zero, entra em seção crítica usando `DAT_100d1124(&DAT_1011e900)`.
2. Obtém o ponteiro em `param_1 + 0xa8` (provável buffer COM primário).
3. Se esse ponteiro não for nulo:
   - chama o método de vtable no offset `+0x48`;
   - chama o método de vtable no offset `+0x34`, passando `0`.
4. Se `param_1 + 0x54` for não nulo, o bit `0x4000` das flags em `*(param_1 + 0x54) + 0x13c` estiver limpo e `param_1 + 0xb0` for não nulo:
   - chama o método de vtable no offset `+8` em `param_1 + 0xb0` (provável `Release`).
5. Se `param_1 + 0x54` for não nulo e o bit `0x4000` das flags em `*(param_1 + 0x54) + 0x13c` estiver limpo:
   - se `param_1 + 0xac` for não nulo, chama o método de vtable no offset `+8`;
   - se `param_1 + 0xa8` for não nulo, chama o método de vtable no offset `+8`.
6. Limpa o bit 0 do byte em `param_1 + 0x35`.
7. Zera os ponteiros em `param_1 + 0xb0`, `param_1 + 0xac` e `param_1 + 0xa8`.
8. Se o flag global `DAT_1011e39c` for diferente de zero, sai da seção crítica usando `DAT_100d1134(&DAT_1011e900)`.
9. Retorna `1`.

## Globais / estruturas

### Globais
- `DAT_1011e39c`: flag/inteiro indicando se o subsistema de sincronização está ativo (inferência).
- `DAT_100d1124`: ponteiro para função de entrada em seção crítica, provavelmente `EnterCriticalSection` (inferência).
- `DAT_1011e900`: estrutura de seção crítica (inferência).
- `DAT_100d1134`: ponteiro para função de saída de seção crítica, provavelmente `LeaveCriticalSection` (inferência).

### Estrutura de `param_1`
- `+0x35`: byte de flags; o bit 0 é limpo ao final.
- `+0x54`: ponteiro para objeto associado (inferência: mesh/surface/entidade), cujas flags estão em `+0x13c`.
- `+0xa8`: ponteiro COM, provável buffer primário (inferência).
- `+0xac`: ponteiro COM, provável buffer secundário (inferência).
- `+0xb0`: ponteiro COM, provável buffer terciário (inferência).

### Estrutura do objeto em `param_1 + 0x54`
- `+0x13c`: flags; o bit `0x4000` controla se os buffers devem ser liberados (inferência).

## Chamadas importantes
- Entrada/saída de seção crítica via ponteiros globais.
- Chamada de método de vtable em `+0x48` no objeto de `+0xa8`.
- Chamada de método de vtable em `+0x34` com argumento `0` no objeto de `+0xa8`.
- Chamadas de método de vtable em `+8` nos objetos de `+0xb0`, `+0xac` e `+0xa8` (provável `Release` de objetos COM).

## Pseudocódigo limpo

```c
int LiberarBuffersCOMDaEntidade(void *entidade)
{
    if (g_lockAtivo != 0) {
        EnterCriticalSection(&g_secaoCritica);
    }

    void **bufferPrimario = (void **)((char *)entidade + 0xa8);

    if (*bufferPrimario != NULL) {
        ChamarVTable(*bufferPrimario, 0x48)(*bufferPrimario);
        ChamarVTable(*bufferPrimario, 0x34)(*bufferPrimario, 0);
    }

    void *objetoAssociado = *(void **)((char *)entidade + 0x54);

    if (objetoAssociado != NULL &&
        (((unsigned int *)objetoAssociado)[0x13c / 4] & 0x4000) == 0) {

        void **bufferTerciario = (void **)((char *)entidade + 0xb0);
        if (*bufferTerciario != NULL) {
            ChamarVTable(*bufferTerciario, 0x08)(*bufferTerciario);
        }
    }

    if (objetoAssociado != NULL &&
        (((unsigned int *)objetoAssociado)[0x13c / 4] & 0x4000) == 0) {

        void **bufferSecundario = (void **)((char *)entidade + 0xac);
        if (*bufferSecundario != NULL) {
            ChamarVTable(*bufferSecundario, 0x08)(*bufferSecundario);
        }

        void **bufferPrimario2 = (void **)((char *)entidade + 0xa8);
        if (*bufferPrimario2 != NULL) {
            ChamarVTable(*bufferPrimario2, 0x08)(*bufferPrimario2);
        }
    }

    ((unsigned char *)entidade)[0x35] &= 0xFE;

    *(void **)((char *)entidade + 0xb0) = NULL;
    *(void **)((char *)entidade + 0xac) = NULL;
    *(void **)((char *)entidade + 0xa8) = NULL;

    if (g_lockAtivo != 0) {
        LeaveCriticalSection(&g_secaoCritica);
    }

    return 1;
}
```