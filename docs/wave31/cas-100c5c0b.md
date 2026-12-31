# Relatório de função decompilada

## Nome provável (inferência)
`FSOUND_Sample_Create` / rotina interna de criação-alocação de sample do FMOD 3.x.  
A função cria ou reutiliza uma entrada na tabela de samples do sistema de som e inicializa uma estrutura `FSOUND_SAMPLE`.

## Assinatura observada
```c
int FUN_100c5c0b(int param_1, uint param_2);
```

- `param_1`: índice do sample.
  - `-2`: cria sample avulso, fora da tabela.
  - `-1`: procura automaticamente o primeiro slot livre.
  - `>= 0`: usa o slot explícito informado.
- `param_2`: flags de modo do sample, posteriormente normalizadas pela função.
- Retorno: ponteiro para a estrutura de sample criada/inicializada, ou `0` em caso de falha.

## Passo a passo

1. Verifica se o sistema de som está inicializado.
   - Se `g_pSoundSystem == NULL`, ou se a tabela de samples for nula e `param_1 != -2`, define erro global `DAT_101337d8 = 2` e retorna `0`.
2. Se o campo `g_pSoundSystem + 0xadc` for zero, ajusta `param_2`:
   - Se tiver `0x100000` e `0x1000`, limpa `0x100000`.
   - Limpa `0x1000`.
3. Normaliza as flags de modo:
   - Se não houver bits `0x60` nem `0x4000000`, ativa `0x20`.
   - Se não houver bits `0x18`, ativa `0x08`.
   - Se não houver bits `0x07`, ativa `0x01`.
   - Se tiver `0x100000` e não tiver `0x81000`, ativa `0x80000`.
   - Se tiver `0x82000`, limpa `0x1000`.
   - Se tiver `0x10`, limpa `0x08`.
   - Se tiver `0x40`, limpa bits correspondentes a `0x04000020`.
   - Se tiver `0x80000`, ativa `0x2000`.
   - Se tiver `0x100000`, ativa `0x4000`.
   - Se não tiver `0x80000000` e `g_pSoundSystem->campo_4 == 0`, limpa `0x80000`.
   - Se tiver `0x400000`, aplica máscara `0xffbffff7` e ativa `0x10`.
4. Se `param_1 == -2`:
   - Aloca uma estrutura de `0x198` bytes via `FUN_100d25e1`.
5. Caso contrário:
   - Se `param_1 == -1`, procura o primeiro slot livre na tabela.
   - Se o índice for maior ou igual à capacidade atual:
     - Aumenta a capacidade em `0x100`.
     - Realoca a tabela com `FUN_100d262a`.
     - Zera os novos slots.
     - Repete a lógica de seleção.
   - Se já existir sample no slot, libera com `FUN_100c6028`.
   - Aloca nova estrutura de `0x198` bytes e armazena no slot.
6. Se a alocação falhar:
   - Define `DAT_101337d8 = 0xc`.
   - Retorna `0`.
7. Se a alocação for bem-sucedida, inicializa campos da estrutura:
   - `+0x146 = 0`
   - `+0x11c = -1`
   - `+0x15c = 1.0f`
   - `+0x118 = -1`
   - `+0x100 = param_1`
   - `+0x10c = 0`, `+0x110 = 0`, `+0x114 = 0`
   - `+0x148 = 0x20ab`
   - `+0x124 = param_2` normalizado
   - `+0x104 = 0`
   - `+0x168 = 0`
   - `+0x170 = 0`
   - `+0x128 = 0xac44`
   - `+0x12c = 0xff`
   - `+0x130 = 0x80`
   - `+0x134 = 0xff`
   - `+0x160 = 0x49742400`
8. Chama `FUN_100ce657(sample)`.
9. Se `(param_2 & 0x81000) == 0`:
   - Chama `FUN_100cf7ed(sample)`.
   - Retorna o sample.
10. Caso contrário:
    - Chama a função no offset `+0x18` da estrutura apontada por `g_pSoundSystem`.
    - Retorna o sample.

## Globais e estruturas (offsets observados)

- `PTR_DAT_1011b8c4`: ponteiro para a estrutura global do sistema de som.
  - `+0x00`: ponteiro/estrutura principal do sistema; usado para verificar inicialização.
  - `+0x04`: campo usado na condição de limpeza de `0x80000`.
  - `+0xadc`: flag/campo que controla ajuste inicial de modo.
  - `+0xaf0`: tabela de samples (`FSOUND_SAMPLE **`).
  - `+0xaf8`: capacidade/quantidade da tabela de samples.
- `DAT_101337d8`: código de erro global.
  - `2`: sistema não pronto (inferência).
  - `0xc`: falha de alocação (inferência).

Estrutura de sample, offsets observados:

- `+0x100`: índice do sample.
- `+0x104`: campo zerado.
- `+0x10c`, `+0x110`, `+0x114`: campos zerados.
- `+0x118`: `-1`.
- `+0x11c`: `-1`.
- `+0x124`: flags de modo.
- `+0x128`: frequência padrão, `0xac44` = 44100.
- `+0x12c`: volume padrão, `0xff`.
- `+0x130`: pan padrão, `0x80`.
- `+0x134`: prioridade padrão, `0xff`.
- `+0x146`: byte zerado.
- `+0x148`: `0x20ab`.
- `+0x15c`: `1.0f`.
- `+0x160`: `0x49742400`.
- `+0x168`: `0`.
- `+0x170`: `0`.

## Chamadas importantes

- `FUN_100d25e1`: alocação de memória com informação de arquivo/linha.
- `FUN_100d262a`: realocação da tabela de samples.
- `FUN_100c6028`: liberação de sample existente no slot.
- `FUN_100ce657`: inicialização adicional do sample.
- `FUN_100cf7ed`: caminho de criação/configuração quando não há flags `0x81000`.
- Chamada indireta em `g_pSoundSystem + 0x18`: provável criação/configuração de sample por backend de hardware (inferência).

## Pseudocódigo limpo

```c
int criar_ou_alocar_sample(int indice, uint modo)
{
    if (g_sistema == NULL ||
        (g_sistema->tabela_samples == NULL && indice != -2)) {
        g_ultimo_erro = 2;
        return 0;
    }

    if (g_sistema->campo_adc == 0) {
        if ((modo & 0x100000) && (modo & 0x1000))
            modo &= ~0x100000;
        modo &= ~0x1000;
    }

    if (!(modo & 0x60) && !(modo & 0x4000000))
        modo |= 0x20;
    if (!(modo & 0x18))
        modo |= 0x08;
    if (!(modo & 0x07))
        modo |= 0x01;
    if ((modo & 0x100000) && !(modo & 0x81000))
        modo |= 0x80000;
    if (modo & 0x82000)
        modo &= ~0x1000;
    if (modo & 0x10)
        modo &= ~0x08;
    if (modo & 0x40)
        modo &= ~0x04000020;
    if (modo & 0x80000)
        modo |= 0x2000;
    if (modo & 0x100000)
        modo |= 0x4000;
    if (!(modo & 0x80000000) && g_sistema->campo_4 == 0)
        modo &= ~0x80000;
    if (modo & 0x400000)
        modo = (modo & 0xffbffff7) | 0x10;

    if (indice == -2) {
        sample = alocar(0x198);
    } else {
        if (indice == -1) {
            indice = 0;
            while (indice < g_sistema->capacidade_samples &&
                   g_sistema->tabela_samples[indice] != 0)
                indice++;
        }

        if (g_sistema->capacidade_samples <= indice) {
            g_sistema->capacidade_samples += 0x100;
            g_sistema->tabela_samples = realocar(
                g_sistema->tabela_samples,
                g_sistema->capacidade_samples * 4
            );
            zerar_novos_slots();
            // repete seleção de slot
        }

        if (g_sistema->tabela_samples[indice] != 0)
            liberar_sample(g_sistema->tabela_samples[indice]);

        g_sistema->tabela_samples[indice] = alocar(0x198);
        sample = g_sistema->tabela_samples[indice];
    }

    if (sample == 0) {
        g_ultimo_erro = 0xc;
        return 0;
    }

    sample->campo_146 = 0;
    sample->campo_11c = -1;
    sample->campo_15c = 1.0f;
    sample->campo_118 = -1;
    sample->indice = indice;
    sample->campo_10c = 0;
    sample->campo_110 = 0;
    sample->campo_114 = 0;
    sample->campo_148 = 0x20ab;
    sample->modo = modo;
    sample->campo_104 = 0;
    sample->campo_168 = 0;
    sample->campo_170 = 0;
    sample->frequencia = 0xac44;
    sample->volume = 0xff;
    sample->pan = 0x80;
    sample->prioridade = 0xff;
    sample->campo_160 = 0x49742400;

    inicializar_sample(sample);

    if ((modo & 0x81000) == 0) {
        configurar_sample_software(sample);
        return sample;
    }

    g_sistema->criar_sample_hardware(sample);
    return sample;
}
```