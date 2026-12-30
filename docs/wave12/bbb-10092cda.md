# FUN_10092cda — provável `StopMusic` / liberação de música associada a objeto

## Assinatura inferida

```c
int StopMusic(void *obj);   // retorno tratado como bool: 1 = sucesso, 0 = falha
```

- `param_1`: ponteiro para um objeto/estrutura que armazena o handle de música em `+0x9fc`.  
  *Inferência:* pode ser entidade, câmera, listener ou outro objeto do jogo que possui música associada.

## Globais e estruturas (offsets)

### Globais

- `DAT_1010b574`: flag/sistema de música. Se for `0`, a função considera o sistema indisponível.
- `DAT_100feaf4`: código de estado/erro. Recebe `2` quando o sistema está indisponível e `0xb` quando não há handle de música.
- `DAT_100d10e8`: ponteiro para função global, chamada com `handle[0x2c]`. *Inferência:* operação de stop/pause de canal.
- `DAT_100d33f0`, `DAT_100d33f4`, `DAT_100d33f8`, `DAT_100d33fc`: vetor/posição padrão de 4 dwords, usado para resetar atributos 3D.
- `DAT_100d33d0`: estrutura/vetor adicional passado ao método virtual `+0x4c`.
- `DAT_1010b570`: escalar adicional passado ao método virtual `+0x4c`. *Inferência:* volume, distância ou parâmetro similar.
- `FUN_10091bd9`: rotina de liberação de memória com arquivo e número de linha.

### Estrutura de música (`MusicForm`, inferida)

| Offset | Campo | Uso |
|---|---|---|
| `+0x00` | `objA` | ponteiro para objeto FMOD/áudio A |
| `+0x04` | `objB` | ponteiro para objeto FMOD/áudio B |
| `+0x2c` | `field_2c` | handle/ID passado para `DAT_100d10e8` |
| `+0x30` | `aux` | bloco auxiliar liberado separadamente |

### Vtable de `objA` (inferida)

- `+0x08`: `Release`
- `+0x44`: método que recebe um vetor/posição (`&local_14`)
- `+0x4c`: método que recebe `(DAT_100d33d0, -1, 0, 0, DAT_1010b570)`

## Passo a passo

1. Obtém `piVar1 = *(int **)(param_1 + 0x9fc)`, o handle de música associado ao objeto.
2. Se `DAT_1010b574 == 0`:
   - define `DAT_100feaf4 = 2`;
   - retorna `0`.
3. Se `piVar1 != NULL`:
   - carrega o vetor padrão `DAT_100d33f0..fc` em variáveis locais;
   - chama `(*DAT_100d10e8)(piVar1[0xb])`;
   - chama o método virtual `+0x44` de `*piVar1`, passando o vetor padrão;
   - se `*piVar1 != NULL`:
     - chama o método virtual `+0x4c`, passando `DAT_100d33d0`, `-1`, `0`, `0`, `DAT_1010b570`;
     - chama `Release` (`+0x08`);
     - zera `*piVar1`;
   - se `piVar1[1] != NULL`:
     - chama `Release`;
     - zera `piVar1[1]`;
   - se `piVar1[0xc] != 0`:
     - libera esse bloco com `FUN_10091bd9(..., 0x21c)`;
   - libera `piVar1` com `FUN_10091bd9(..., 0x21f)`;
   - zera `*(param_1 + 0x9fc)`;
   - retorna `1`.
4. Se `piVar1 == NULL`:
   - define `DAT_100feaf4 = 0xb`;
   - retorna `0`.

## Pseudocódigo limpo

```c
int StopMusic(void *obj)
{
    MusicForm *mf = *(MusicForm **)((char *)obj + 0x9fc);

    if (!g_musicSystem) {          // DAT_1010b574
        g_status = 2;              // DAT_100feaf4
        return 0;
    }

    if (mf == NULL) {
        g_status = 0xb;            // DAT_100feaf4
        return 0;
    }

    Vec4 defaultPos = g_defaultPos; // DAT_100d33f0..fc

    g_stopOrPause(mf->field_2c);    // (*DAT_100d10e8)(...)

    if (mf->objA != NULL) {
        mf->objA->Method_44(&defaultPos);
        mf->objA->Method_4c(&g_data_100d33d0, -1, 0, 0, g_scalar_1010b570);
        mf->objA->Release();
        mf->objA = NULL;
    }

    if (mf->objB != NULL) {
        mf->objB->Release();
        mf->objB = NULL;
    }

    if (mf->aux != NULL) {
        FreeMem(0, mf->aux, source_file, 0x21c);
    }

    FreeMem(0, mf, source_file, 0x21f);
    *(MusicForm **)((char *)obj + 0x9fc) = NULL;

    return 1;
}
```

*Nota:* nomes como `StopMusic`, `MusicForm`, `Release`, `Method_44` e `Method_4c` são inferências; os nomes reais podem diferir. Os offsets, chamadas e sequência de liberação correspondem ao código decompilado.