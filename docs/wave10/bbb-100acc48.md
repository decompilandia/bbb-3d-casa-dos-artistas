# Relatório de função `FUN_100acc48`

## Nome provável
`InitEAXSample` / `CreateEAXSample` — inicialização de um sample/objeto de áudio EAX (inferência: string `"FSOUND_EAX_Sample"`, GUIDs, parâmetros de áudio e chamadas EAX).

## Assinatura inferida
```c
int InitEAXSample(void);
```
- Sem parâmetros explícitos.
- Retorno: `1` em sucesso, `0` em falha.

## Passo a passo
1. Libera o objeto global `DAT_1011e394`, se existir, chamando seu método de liberação (`vtable[+0x08]`), e zera o ponteiro.
2. Se `DAT_1011e39c != 0`, chama a função apontada por `DAT_100d1124` sobre `DAT_1011e900` (inferência: lock/entrada em seção crítica).
3. Aloca um objeto de 4096 bytes via `FUN_1008a8f9(0xfffffffe, 0x1000)` e guarda em `DAT_1011e390`.
4. Se a alocação falhar, segue para finalização e retorna `0`.
5. Define o nome do objeto como `"FSOUND_EAX_Sample"` via `FUN_10076d50`.
6. Preenche campos do objeto:
   - `+0x13c = 0x1031`
   - `+0x10c = 100`
   - `+0x114 = 100`
   - `+0x12c/+300 = 0xac44` (44100, inferência: sample rate)
   - `+0x130 = 0xff`
   - `+0x134 = 0x80`
   - `+0x138 = 0xff`
7. Chama o método em `obj+0x169`; se falhar, libera o objeto e retorna falha.
8. Obtém uma interface via `QueryInterface`-like em `obj+0x161`, usando GUID `DAT_100d3440`, saída em `DAT_1011e798`.
9. Se essa chamada falhar, libera o objeto e retorna falha.
10. Obtém outra interface via `DAT_1011e798`, usando GUID `DAT_100d3430`, saída em `DAT_1011e394`.
11. Se falhar, libera `DAT_1011e798` e retorna falha.
12. Zera `DAT_1011e794`.
13. Chama `FUN_100acc05` com vários índices de preset/parâmetro EAX. A sequência exige sucesso em quase todos; se todos os testados forem bem-sucedidos, chama também `FUN_100acc05(0xf)`.
14. Se `DAT_1011e794 != 0`:
    - Se bit `4` estiver ativo, define `local_8 = -10000` (`0xffffd8f0`) e chama `DAT_1011e394->vtable[+0x10]` com `&DAT_100d3920`, `2`, `0`, `0`, `&local_8`, `4` (inferência: ajuste de propriedade/ambiente).
    - Se `DAT_1011e39c != 0`, chama a função apontada por `DAT_100d1134` sobre `DAT_1011e900` (inferência: unlock/saída da seção crítica).
    - Retorna `1`.
15. Se `DAT_1011e794 == 0`, libera `DAT_1011e394`, `DAT_1011e798`, libera `DAT_1011e390`, zera ponteiros e segue para finalização.
16. Na finalização, se `DAT_1011e39c != 0`, chama `*DAT_100d1134(&DAT_1011e900)` e retorna `0`.

## Globais e estruturas (offsets)
| Símbolo/offset | Uso inferido |
|---|---|
| `DAT_1011e390` | Objeto sample/alocado; nome `"FSOUND_EAX_Sample"` |
| `DAT_1011e394` | Interface principal liberada/obtida; usada em `vtable[+0x08]` (Release) e `vtable[+0x10]` (SetProperty/ajuste) |
| `DAT_1011e798` | Interface secundária obtida via GUID `DAT_100d3440` |
| `DAT_1011e794` | Flags/bitmask de sucesso/configuração EAX |
| `DAT_1011e39c` | Flag de ativação de lock/critical section |
| `DAT_1011e900` | Estrutura de sincronização (inferência: critical section) |
| `DAT_100d1124` | Ponteiro para rotina de lock/entrada |
| `DAT_100d1134` | Ponteiro para rotina de unlock/saída |
| `DAT_100d3440` | GUID/interface 1 |
| `DAT_100d3430` | GUID/interface 2 |
| `DAT_100d3920` | Identificador/propriedade usada no ajuste final |
| `obj+0x10c` | Campo numérico, valor `100` |
| `obj+0x114` | Campo numérico, valor `100` |
| `obj+0x12c`/`+300` | Campo numérico, valor `0xac44` (44100) |
| `obj+0x130` | Campo numérico, valor `0xff` |
| `obj+0x134` | Campo numérico, valor `0x80` |
| `obj+0x138` | Campo numérico, valor `0xff` |
| `obj+0x13c` | Campo numérico/flags, valor `0x1031` |
| `obj+0x161` | Ponteiro para objeto/interface usado na primeira `QueryInterface` |
| `obj+0x169` | Método de criação/inicialização, retorna `char`/bool |

## Chamadas importantes
- `FUN_1008a8f9(0xfffffffe, 0x1000)` — alocação de objeto (inferência).
- `FUN_10076d50(obj, "FSOUND_EAX_Sample")` — definição de nome (inferência).
- `FUN_100acc05(int index)` — aplicação de preset/parâmetro EAX; índices usados: `0,1,2,3,4,5,6,7,8,9,10,0xb,0xc,0xd,0xe`, e `0xf` condicional.
- `*DAT_100d1124` / `*DAT_100d1134` — lock/unlock sobre `DAT_1011e900` (inferência).
- Vtable `+0x08` — Release.
- Vtable `+0x10` — ajuste de propriedade com valor `-10000`.
- Vtable via `obj+0x161` e `obj+0x169` — criação/obtenção de interfaces.

## Pseudocódigo limpo
```c
int InitEAXSample(void)
{
    if (g_mainIface != NULL) {
        g_mainIface->Release();
        g_mainIface = NULL;
    }

    if (g_lockFlag != 0)
        LockFn(&g_sync);

    g_sample = AllocObject(-2, 0x1000);
    if (g_sample == NULL)
        goto finish_fail;

    SetObjectName(g_sample, "FSOUND_EAX_Sample");

    g_sample->field_13c = 0x1031;
    g_sample->field_10c = 100;
    g_sample->field_114 = 100;
    g_sample->field_12c = 0xac44;   /* 44100 */
    g_sample->field_130 = 0xff;
    g_sample->field_134 = 0x80;
    g_sample->field_138 = 0xff;

    if (!g_sample->CreateOrInit()) { /* vtable +0x169 */
        FreeObject(g_sample);
        g_sample = NULL;
        goto finish_fail;
    }

    hr = g_sample->ifacePtr->QueryInterface(&GUID_100d3440, &g_secondaryIface); /* +0x161 */
    if (hr != 0) {
        FreeObject(g_sample);
        g_sample = NULL;
        g_mainIface = NULL;
        goto finish_fail;
    }

    hr = g_secondaryIface->QueryInterface(&GUID_100d3430, &g_mainIface);
    if (hr != 0) {
        g_secondaryIface->Release();
        g_secondaryIface = NULL;
        FreeObject(g_sample);
        g_sample = NULL;
        g_mainIface = NULL;
        goto finish_fail;
    }

    g_eaxFlags = 0;

    if (ApplyEAXPreset(0) &&
        ApplyEAXPreset(1) &&
        ApplyEAXPreset(0xb) &&
        ApplyEAXPreset(0xc) &&
        ApplyEAXPreset(0xd) &&
        ApplyEAXPreset(2) &&
        ApplyEAXPreset(3) &&
        ApplyEAXPreset(5) &&
        ApplyEAXPreset(6) &&
        ApplyEAXPreset(7) &&
        ApplyEAXPreset(8) &&
        ApplyEAXPreset(9) &&
        ApplyEAXPreset(10) &&
        ApplyEAXPreset(0xe) &&
        ApplyEAXPreset(4)) {
        ApplyEAXPreset(0xf);
    }

    if (g_eaxFlags != 0) {
        if (g_eaxFlags & 4) {
            int value = -10000;
            g_mainIface->SetProperty(&GUID_100d3920, 2, 0, 0, &value, 4); /* vtable +0x10 */
        }

        if (g_lockFlag != 0)
            UnlockFn(&g_sync);

        return 1;
    }

    /* Falha de configuração EAX: cleanup */
    if (g_mainIface != NULL) {
        g_mainIface->Release();
        g_mainIface = NULL;
    }
    if (g_secondaryIface != NULL) {
        g_secondaryIface->Release();
        g_secondaryIface = NULL;
    }
    FreeObject(g_sample);
    g_sample = NULL;

finish_fail:
    if (g_lockFlag != 0)
        UnlockFn(&g_sync);

    return 0;
}
```