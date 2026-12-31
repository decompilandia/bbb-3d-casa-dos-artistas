# Relatório de decompilação — `FUN_1006dca0`

## Nome provável
**Construtor de cópia de um objeto composto** (classe não identificada pelos símbolos disponíveis).  
A função recebe `this` em `param_1` e uma instância-fonte em `param_2`, aloca/copía vetores internos e retorna `param_1`.  
*(inferência: comportamento típico de copy constructor)*

## Assinatura observada
```c
undefined1 * __thiscall FUN_1006dca0(undefined1 *param_1, undefined1 *param_2)
```

- `param_1` / `this`: ponteiro para o objeto de destino.
- `param_2`: ponteiro para o objeto-fonte.
- Retorno: `param_1`.

## Layout inferido do objeto
Offsets relativos a `this` / fonte:

| Offset | Tipo observado | Descrição inferida |
|---|---:|---|
| `+0x00` | `byte` | Campo copiado diretamente da fonte |
| `+0x04` | ponteiro | Início do vetor A de elementos de 4 bytes |
| `+0x08` | ponteiro | Fim lógico do vetor A |
| `+0x0C` | ponteiro | Fim de capacidade do vetor A |
| `+0x10` | `byte` | Recebe `local_81` no decompilado |
| `+0x14` | ponteiro | Início do vetor B de elementos de 100 bytes (`0x64`) |
| `+0x18` | ponteiro | Fim lógico do vetor B |
| `+0x1C` | ponteiro | Fim de capacidade do vetor B |
| `+0x20` | `byte` | Recebe `local_81` no decompilado |
| `+0x24` | ponteiro | Início do vetor C de elementos de 4 bytes |
| `+0x28` | ponteiro | Fim lógico do vetor C |
| `+0x2C` | ponteiro | Fim de capacidade do vetor C |
| `+0x30` a `+0x48` | 7 dwords | Zerados ao final |

## Passo a passo

1. Configura tratamento de exceções (`SEH`).
2. Copia o byte em `+0x00` da fonte para o destino.
3. Calcula a quantidade de elementos do vetor A da fonte:
   - `(fonte.+0x08 - fonte.+0x04) >> 2`
   - se negativo, usa `0`.
4. Aloca `quantidade * 4` bytes com `operator_new`.
5. Copia o intervalo `[fonte.+0x04, fonte.+0x08)` para o novo buffer via `FUN_10069020`.
6. Atualiza `destino.+0x04`, `destino.+0x08` e `destino.+0x0C`.
7. Atribui `destino.+0x10 = local_81`.
   - *(inferência/observação: no decompilado, `local_81` é usado antes de `FUN_1005c3d0(&local_81)`; pode ser artefato de variável não resolvida.)*
8. Zera os ponteiros do vetor B: `+0x14`, `+0x18`, `+0x1C`.
9. Atribui `destino.+0x20 = local_81`.
10. Zera os ponteiros do vetor C: `+0x24`, `+0x28`, `+0x2C`.
11. Define `local_4 = 2`.
12. Calcula a quantidade de elementos do vetor C da fonte:
    - `(fonte.+0x28 - fonte.+0x24) >> 2`
13. Redimensiona o vetor C do destino para a quantidade da fonte:
    - se precisa crescer, constrói elementos adicionais;
    - se precisa encolher, destrói elementos excedentes.
14. Chama `FUN_1005c3d0(&local_81)`.
15. Define `local_4 = 3`.
16. Inicializa variáveis locais:
    - `local_60 = local_5f = local_5e = 0`
    - chama `FUN_1000c180()` várias vezes
    - `local_2c = 0x3f800000` (`1.0f`)
    - chama `FUN_1000c180()`
    - `local_1c = 0x3f800000` (`1.0f`)
    - chama `FUN_1000c180()`
17. Define `local_4 = 4`.
18. Calcula a quantidade de elementos do vetor B da fonte:
    - `(fonte.+0x18 - fonte.+0x14) / 100`
19. Redimensiona o vetor B do destino para a quantidade da fonte, usando helpers de construção/destruição.
20. Define `local_4 = 2`.
21. Para cada elemento do vetor C da fonte:
    - `destino.C[i] = fonte.C[i]->+0x170`
    - chama helper de cópia/construção sobre o elemento correspondente do vetor B da fonte:
      - `FUN_1006f2e0(fonte.B + i * 100)`
      - *(inferência: o destino do elemento B é implícito via `this`/ECX e corresponde a `destino.B + i * 100`)*
22. Zera os campos `+0x30`, `+0x34`, `+0x38`, `+0x3C`, `+0x40`, `+0x44`, `+0x48`.
23. Restaura `ExceptionList`.
24. Retorna `param_1`.

## Chamadas importantes

| Chamada | Papel inferido |
|---|---|
| `operator_new` | Alocação do buffer do vetor A |
| `FUN_10069020` | Cópia de intervalo de elementos do vetor A |
| `FUN_1003a3f0` | Helper de tamanho/contagem de vetor de 4 bytes |
| `FUN_10086940` | Construção de elementos adicionais no vetor C |
| `FUN_10081660` | Destruição de elementos excedentes no vetor C |
| `FUN_1005c3d0` | Inicialização/transformação de variável local `local_81` |
| `FUN_1000c180` | Construção/inicialização de subestrutura local |
| `FUN_1006f4d0` | Helper de tamanho/contagem do vetor B |
| `FUN_1006f6c0` | Construção de elementos adicionais no vetor B |
| `FUN_1006fa30` | Destruição de elementos excedentes no vetor B |
| `FUN_1006f2e0` | Cópia/construção de elemento do vetor B a partir da fonte |
| `FUN_1006f2a0` | Chamada auxiliar entre redimensionamento e loop de cópia |

## Pseudocódigo limpo

```c
Objeto* copiar_objeto(Objeto* dst, const Objeto* src)
{
    // SEH omitido para clareza

    dst->campo00 = src->campo00;

    // Vetor A: cópia rasa dos ponteiros/elementos de 4 bytes
    size_t countA = (src->A_end - src->A_begin) >> 2;
    if (countA < 0) countA = 0;

    void* novoA = operator_new(countA * 4);
    dst->A_begin = novoA;
    dst->A_end = copiar_intervalo(src->A_begin, src->A_end, novoA);
    dst->A_cap = dst->A_end;

    dst->campo10 = local_81; // ver observação sobre local_81
    dst->B_begin = dst->B_end = dst->B_cap = 0;

    dst->campo20 = local_81;
    dst->C_begin = dst->C_end = dst->C_cap = 0;

    // Redimensiona vetor C para o tamanho da fonte
    size_t countC_src = (src->C_begin != 0)
        ? (src->C_end - src->C_begin) >> 2
        : 0;

    size_t countC_dst = (dst->C_begin != 0)
        ? (dst->C_end - dst->C_begin) >> 2
        : 0;

    if (countC_dst < countC_src) {
        void* fim = dst->C_end;
        size_t faltam = countC_src - tamanho_vetor_C(dst);
        construir_elementos_C(fim, faltam, &countC_dst);
    } else {
        size_t atual = tamanho_vetor_C(dst);
        if (countC_src < atual) {
            destruir_elementos_C(dst->C_begin + countC_src * 4, dst->C_end);
        }
    }

    inicializar_local_81(&local_81);

    // Inicializações locais omitidas/parcialmente resolvidas
    // local_60 = local_5f = local_5e = 0;
    // ... chamadas FUN_1000c180 ...
    // local_2c = 1.0f;
    // ... chamadas FUN_1000c180 ...
    // local_1c = 1.0f;
    // ... chamadas FUN_1000c180 ...

    // Redimensiona vetor B para o tamanho da fonte
    size_t countB_src = (src->B_begin != 0)
        ? (src->B_end - src->B_begin) / 100
        : 0;

    size_t countB_dst = tamanho_vetor_B(dst);

    if (countB_dst < countB_src) {
        void* fim = dst->B_end;
        size_t faltam = countB_src - tamanho_vetor_B(dst);
        construir_elementos_B(fim, faltam, &local_70);
    } else {
        size_t atual = tamanho_vetor_B(dst);
        if (countB_src < atual) {
            destruir_elementos_B(dst->B_begin + countB_src * 100, dst->B_end);
        }
    }

    auxiliar_antes_loop();

    // Copia referências do vetor C e elementos do vetor B
    size_t i = 0;
    for (i = 0;
         src->C_begin != 0 &&
         i < ((src->C_end - src->C_begin) >> 2);
         ++i)
    {
        dst->C_begin[i] = src->C_begin[i]->campo_170;
        copiar_elemento_B(src->B_begin + i * 100);
    }

    dst->campo30 = 0;
    dst->campo34 = 0;
    dst->campo38 = 0;
    dst->campo3C = 0;
    dst->campo40 = 0;
    dst->campo44 = 0;
    dst->campo48 = 0;

    return dst;
}
```

## Observações finais
- A função é fortemente baseada em vetores internos com semântica de `std::vector` (início, fim, capacidade).
- O vetor B usa elementos de 100 bytes; o vetor A e o vetor C usam elementos de 4 bytes.
- A atribuição de `local_81` aos campos `+0x10` e `+0x20` aparece antes da chamada que inicializa `local_81`; isso deve ser tratado como possível artefato do decompilador. *(inferência)*
- Os nomes exatos das classes e dos helpers não podem ser determinados apenas pelo trecho fornecido. *(inferência)*