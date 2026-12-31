# Relatório de tradução — `FUN_100d09de`

## Nome provável (inferência)
Rotina de acesso/consulta a superfície ou buffer gráfico, possivelmente leitura de descritor/retângulo e atualização de parâmetro de saída. O nome exato não pode ser determinado apenas pelo decompilado.

## Assinatura provável (inferência)
```c
bool FUN_100d09de(
    void *param_1,          // objeto/superfície/buffer de origem (inferência)
    uint32_t param_2,       // valor usado no descritor inicial (inferência)
    uint32_t param_3,       // entrada/saída de dimensão ou contagem (inferência)
    void *param_4,          // destino para cópia de 0x94 bytes (inferência)
    uint32_t *param_5       // ponteiro opcional de saída (inferência)
);
```

## Passo a passo
1. Zera uma estrutura de `0xa8` bytes (`local_dc`).
2. Define `local_dc[0] = 0xa8` (campo de tamanho da estrutura).
3. Define o campo no offset `+0x18` da mesma estrutura como `param_2`.
4. Chama `DAT_10100390(param_1, &estrutura_0xa8, 3)`.
   - Se retornar diferente de `0`, a função retorna `false`.
5. Zera uma estrutura de `0x18` bytes (`local_1c`).
6. Preenche essa estrutura:
   - `+0x00 = 0x18`
   - `+0x04 = local_d0` (campo lido/preenchido pela chamada anterior, offset `+0x0c` da estrutura de `0xa8`)
   - `+0x08 = param_3`
   - `+0x0c = 1`
   - `+0x10 = 0x94`
   - `+0x14 = &local_170` (buffer de 148 bytes)
7. Chama `DAT_1010038c(param_1, &estrutura_0x18, 2)`.
   - Guarda em `bVar2` se o retorno foi `0`.
8. Se `bVar2` for verdadeiro, copia `0x94` bytes de `local_170` para `param_4` via `FUN_10099c40`.
9. Zera outra estrutura de `0x18` bytes (`local_34`).
10. Preenche essa estrutura:
    - `+0x00 = 0x18`
    - `+0x04 = *(local_170 + 4)`
    - `+0x08 = 1`
    - `+0x0c = 0` (permanece zerado)
    - `+0x10 = 4`
    - `+0x14 = &param_3`
11. Chama `DAT_10100388(param_1, &estrutura_0x18_2, 0)`.
12. Se essa chamada retornar `0` e `param_5 != NULL`, define `*param_5 = param_3`.
13. Retorna `bVar2`, ou seja, o sucesso da segunda chamada (`DAT_1010038c`), desde que a primeira também tenha sido bem-sucedida.

## Globais e estruturas (offsets observados)

### Estrutura 1 — `local_dc`, tamanho `0xa8`
- `+0x00`: `local_dc[0] = 0xa8` (tamanho da estrutura)
- `+0x0c`: `local_d0` (lido/preenchido pela chamada `DAT_10100390`; inferência)
- `+0x18`: `local_c4 = param_2`

### Estrutura 2 — `local_1c`, tamanho `0x18`
- `+0x00`: `0x18`
- `+0x04`: `local_d0`
- `+0x08`: `param_3`
- `+0x0c`: `1`
- `+0x10`: `0x94`
- `+0x14`: ponteiro para `local_170`

### Buffer intermediário
- `local_170`: buffer de `148` bytes (`0x94`)

### Estrutura 3 — `local_34`, tamanho `0x18`
- `+0x00`: `0x18`
- `+0x04`: `*(local_170 + 4)`
- `+0x08`: `1`
- `+0x0c`: `0`
- `+0x10`: `4`
- `+0x14`: `&param_3`

## Chamadas importantes
- `DAT_10100390(param_1, &estrutura_0xa8, 3)` — primeira operação sobre `param_1`; sucesso necessário para continuar.
- `DAT_1010038c(param_1, &estrutura_0x18, 2)` — segunda operação; seu sucesso define o valor de retorno.
- `FUN_10099c40(param_4, local_170, 0x94)` — copia 148 bytes do buffer intermediário para `param_4`.
- `DAT_10100388(param_1, &estrutura_0x18_2, 0)` — terceira operação; pode atualizar `param_3` indiretamente e habilita escrita em `*param_5`.

## Pseudocódigo limpo
```c
bool FUN_100d09de(void *p1, uint32_t p2, uint32_t p3,
                   void *p4, uint32_t *p5)
{
    struct { uint8_t data[0xa8]; } desc168;
    memset(&desc168, 0, 0xa8);

    *(uint32_t *)&desc168.data[0x00] = 0xa8;   // tamanho
    *(uint32_t *)&desc168.data[0x18] = p2;     // campo +0x18

    if (DAT_10100390(p1, &desc168, 3) != 0) {
        return false;
    }

    uint32_t local_d0 = *(uint32_t *)&desc168.data[0x0c]; // inferência

    struct { uint8_t data[0x18]; } req24;
    memset(&req24, 0, 0x18);

    *(uint32_t *)&req24.data[0x00] = 0x18;
    *(uint32_t *)&req24.data[0x04] = local_d0;
    *(uint32_t *)&req24.data[0x08] = p3;
    *(uint32_t *)&req24.data[0x0c] = 1;
    *(uint32_t *)&req24.data[0x10] = 0x94;

    uint8_t buffer148[0x94];
    *(void **)&req24.data[0x14] = buffer148;

    int r2 = DAT_1010038c(p1, &req24, 2);
    bool ok = (r2 == 0);

    if (ok) {
        FUN_10099c40(p4, buffer148, 0x94);
    }

    struct { uint8_t data[0x18]; } req24b;
    memset(&req24b, 0, 0x18);

    *(uint32_t *)&req24b.data[0x00] = 0x18;
    *(uint32_t *)&req24b.data[0x04] = *(uint32_t *)(buffer148 + 4);
    *(uint32_t *)&req24b.data[0x08] = 1;
    *(uint32_t *)&req24b.data[0x10] = 4;
    *(void **)&req24b.data[0x14] = &p3;

    int r3 = DAT_10100388(p1, &req24b, 0);
    if (r3 == 0 && p5 != NULL) {
        *p5 = p3;
    }

    return ok;
}
```