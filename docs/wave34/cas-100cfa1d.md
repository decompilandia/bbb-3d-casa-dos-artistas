# Relatório de tradução — `FUN_100cfa1d`

## Nome provável
`FSOUND_Sample_Lock` (ou equivalente interno de bloqueio de região de uma amostra FMOD) — **inferência** baseada na assinatura, no comportamento de retorno de dois ponteiros/tamanhos e na string de origem FMOD (`F:\dev\fmodsrc372win\...`).

## Assinatura provável
```c
int FSOUND_Sample_Lock_like(
    void *sample,          // param_1
    int offset,            // param_2
    int length,            // param_3
    void **ptr1,           // param_4
    void **ptr2,           // param_5
    unsigned int *len1,    // param_6
    unsigned int *len2     // param_7
);
```

## Visão geral
A função bloqueia uma região de dados de uma amostra de som e devolve até duas regiões contíguas (com wrap-around quando o pedido cruza o fim do buffer). Retorna `1` em sucesso e `0` em falha, zerando as saídas no caminho de erro.

## Passo a passo
1. Lê `flags` em `sample + 0x124`.
2. Calcula o tamanho total em bytes (`bytes_total`) a partir de `sample + 0x10c`, aplicando:
   - `<< 1` se bit `0x40` estiver ativo;
   - multiplicação por `sample + 0x120` se não houver bit `0x40` e houver bit `0x4000000`;
   - `<< 1` adicional se bit `0x10` estiver ativo.
3. Obtém o ponteiro base de dados em `sample + 0x104`.
4. Se bit `0x4000000` estiver ativo:
   - se bit `0x4000` estiver desativado, exige que `sample + 0x178` seja nulo; caso contrário falha; aloca buffer auxiliar com `FUN_100d25e1(0, length, arquivo, 0x462)` e salva em `sample + 0x178`;
   - se bit `0x4000` estiver ativo, usa o buffer já existente em `sample + 0x178`.
5. Limita `length` a `bytes_total` se necessário.
6. Valida `offset`, `length` e `offset < bytes_total`; caso contrário vai para falha.
7. Se `sample + 0x118 >= 0`, executa um pequeno ajuste de borda/loop em até `sample + 0x120` canais/blocos, copiando bytes de posições próximas a `sample + 0x10c` para a posição `sample + 0x118`.
8. Define `sample + 0x118 = -1`.
9. Se a região pedida ultrapassa o fim do buffer:
   - define `*ptr1` como base ou base+offset conforme flags;
   - `*len1 = bytes_total - offset`;
   - `*ptr2 = base`;
   - `*len2 = offset + length - bytes_total`.
10. Caso contrário:
    - ajusta base com offset conforme flags;
    - `*ptr1 = base`;
    - `*len1 = length`;
    - `*ptr2 = 0`;
    - `*len2 = 0`.
11. Armazena `offset` em `sample + 0x180`.
12. Retorna `1`.

## Campos/offsets da estrutura (inferência)
| Offset | Uso observado |
|---|---|
| `+0x104` | ponteiro base dos dados da amostra |
| `+0x10c` | valor base para cálculo de tamanho; também usado como deslocamento no ajuste de borda |
| `+0x118` | índice/posição auxiliar; se `>= 0`, dispara ajuste; depois vira `-1` |
| `+0x120` | multiplicador de canais/blocos ou quantidade de iterações |
| `+0x124` | flags de formato/estado |
| `+0x178` | buffer auxiliar alocado/reutilizado em casos de streaming |
| `+0x180` | offset atualmente bloqueado |

## Flags observadas em `+0x124` (significado parcial, inferência)
- `0x08`: usado no ajuste de borda para cópia de 1 byte.
- `0x10`: provável estéreo; dobra tamanhos e habilita cópias de 4 bytes.
- `0x20`: aparece combinado em `0x4000020`; usado em condições de ajuste.
- `0x40`: provável 16 bits; dobra tamanhos e habilita cópias de 2/4 bytes.
- `0x4000`: provável modo hardware/cache; altera uso do buffer auxiliar e do offset.
- `0x4000000`: provável modo streaming/dinâmico; ativa alocação/reuso de buffer auxiliar e multiplicação por `+0x120`.

## Chamadas importantes
- `FUN_100d25e1(0, param_3, s_F__dev_fmodsrc372win_src_sound_s_1011da84, 0x462)`: alocação de memória com informação de arquivo/linha, usada para buffer auxiliar.
- Caminho `LAB_100cfc35`: falha; zera `*param_4`, `*param_5`, `*param_6`, `*param_7` e retorna `0`.

## Pseudocódigo limpo
```c
int Sample_Lock_like(void *s, int offset, int length,
                     void **ptr1, void **ptr2,
                     unsigned *len1, unsigned *len2)
{
    uint flags = *(uint *)((char *)s + 0x124);
    int base_size = *(int *)((char *)s + 0x10c);
    int total = base_size;

    int is16 = flags & 0x40;
    if (!is16) {
        if (flags & 0x4000000)
            total *= *(int *)((char *)s + 0x120);
    } else {
        total <<= 1;
    }
    if (flags & 0x10)
        total <<= 1;

    void *data = *(void **)((char *)s + 0x104);

    if (flags & 0x4000000) {
        if (!(flags & 0x4000)) {
            if (*(int *)((char *)s + 0x178) != 0)
                goto fail;
            data = FUN_100d25e1(0, length, "F:\\dev\\fmodsrc372win\\src\\sound\\...", 0x462);
            *(void **)((char *)s + 0x178) = data;
        } else {
            data = *(void **)((char *)s + 0x178);
        }
    }

    if (total < length)
        length = total;

    if (offset < total && offset >= 0 && length >= 0) {
        if (*(int *)((char *)s + 0x118) >= 0) {
            int stride = *(int *)((char *)s + 0x10c);
            if (is16) stride <<= 1;
            if (flags & 0x10) stride <<= 1;

            int channels = (flags & 0x4000000)
                           ? *(int *)((char *)s + 0x120)
                           : 1;

            void *p = *(void **)((char *)s + 0x104);
            int pos = *(int *)((char *)s + 0x118);

            for (int c = 0; c < channels; c++) {
                if (((flags & 0x10) && (flags & 0x4000020)) ||
                    ((flags & 0x08) && (flags & 0x40))) {
                    *(unsigned short *)((char *)p + pos * 2) =
                        *(unsigned short *)((char *)p + 4 + base_size * 2);
                }
                if ((flags & 0x10) && (flags & 0x40)) {
                    *(unsigned int *)((char *)p + pos * 4) =
                        *(unsigned int *)((char *)p + 4 + base_size * 4);
                }
                if ((flags & 0x08) && (flags & 0x4000020)) {
                    *(unsigned char *)((char *)p + pos) =
                        *(unsigned char *)((char *)p + base_size + 4);
                }
                p = (char *)p + stride + 8;
            }
        }

        *(int *)((char *)s + 0x118) = -1;

        flags = *(uint *)((char *)s + 0x124);

        if (total < length + offset) {
            if (!(flags & 0x4000000) || (flags & 0x4000))
                *ptr1 = (char *)data + offset;
            else
                *ptr1 = data;

            *len1 = total - offset;
            *ptr2 = data;
            *len2 = offset + length - total;
        } else {
            if (!(flags & 0x4000000) || (flags & 0x4000))
                data = (char *)data + offset;

            *ptr1 = data;
            *len1 = length;
            *ptr2 = 0;
            *len2 = 0;
        }

        *(int *)((char *)s + 0x180) = offset;
        return 1;
    }

fail:
    *ptr1 = 0;
    *ptr2 = 0;
    *len1 = 0;
    *len2 = 0;
    return 0;
}
```