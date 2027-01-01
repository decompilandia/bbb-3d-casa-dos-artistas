# Relatório de função decompilada

## Nome provável
`DefinirVolumeDeCanal` / `Channel_SetVolume` (inferência), função de ajuste de volume de um objeto de canal/áudio.

## Assinatura observada
```c
undefined4 FUN_100ccf2f(int param_1, int param_2, undefined4 param_3)
```

- `param_1`: ponteiro para estrutura/objeto de áudio (inferência).
- `param_2`: valor de volume desejado; `-1` é tratado como padrão `0x80` (128).
- `param_3`: parâmetro repassado para `FUN_100d025b`; tipo/uso não determinado pelo trecho (inferência).
- Retorno: `0` em caso de falha/estado bloqueado; `1` em caso de sucesso.

## Passo a passo
1. Verifica se o campo no offset `+0xcc` do objeto é diferente de zero.
   - Se for, define a global `DAT_101337d8 = 0xe` e retorna `0`.
2. Se `param_2 == -1`, substitui por `0x80` (128).
3. Compara o volume atual em `param_1 + 0x2c` com o novo valor.
   - Se forem diferentes:
     - Lê o ponteiro em `param_1 + 0xc4`.
     - Atualiza `param_1 + 0x2c` com o novo volume.
     - Se o ponteiro lido não for nulo:
       - Se `param_2 < 0x80`, calcula `iVar2` a partir da tabela `DAT_1011d2c8`, no índice `param_2 * 2`.
       - Caso contrário, calcula `iVar2` a partir da base `s_F__dev_fmodsrc372win_src_fsound__1011dab0`, com deslocamento `param_2 * -8 + 0x10`, negando o inteiro lido.
       - Chama o método virtual no offset `0x40` da vtable do objeto apontado por `param_1 + 0xc4`, passando `iVar2`.
4. Chama `FUN_100d025b(param_1, param_2, param_3)`.
5. Retorna `1`.

## Globais e estruturas (offsets)
- `param_1 + 0x2c`: volume atual armazenado no objeto (inferência).
- `param_1 + 0xc4`: ponteiro para objeto/canal associado, possivelmente FMOD (inferência).
- `param_1 + 0xcc`: flag de estado bloqueado/erro; se não zero, impede a operação (inferência).
- `DAT_101337d8`: código de erro global; recebe `0xe` quando a operação é bloqueada.
- `DAT_1011d2c8`: tabela de inteiros usada para volumes menores que `0x80`.
- `s_F__dev_fmodsrc372win_src_fsound__1011dab0`: base global usada no cálculo para volumes `>= 0x80`; pode ser artefato de decompilação ou estrutura adjacente (inferência).
- Vtable do objeto em `param_1 + 0xc4`: método no offset `0x40` é chamado com o valor calculado.

## Chamadas importantes
- `FUN_100d025b(param_1, param_2, param_3)`: atualização complementar do objeto/estado após ajuste de volume (inferência).
- Chamada virtual `(**(code **)(*piVar1 + 0x40))(piVar1, iVar2)`: aplicação do valor calculado ao objeto associado.

## Pseudocódigo limpo
```c
uint AjustarVolume(void *obj, int volume, undefined4 param3)
{
    if (obj->campo_cc != 0) {
        g_ultimoErro = 0x0e;
        return 0;
    }

    if (volume == -1) {
        volume = 0x80;
    }

    if (obj->volumeAtual != volume) {
        void **canal = obj->canalAssociado;
        obj->volumeAtual = volume;

        if (canal != NULL) {
            int valorHardware;

            if (volume < 0x80) {
                valorHardware = tabelaVolume[volume * 2];
            } else {
                valorHardware = -*(int *)((char *)baseGlobal + volume * -8 + 0x10);
            }

            canal->vtable_metodo_0x40(canal, valorHardware);
        }
    }

    AtualizarEstadoComplementar(obj, volume, param3);
    return 1;
}
```