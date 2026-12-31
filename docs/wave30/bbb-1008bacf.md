# Relatório de tradução — `FUN_1008bacf`

## Nome provável
`Stream_Read` / leitura de bytes de um stream para buffer (inferência).

## Assinatura provável
```c
unsigned char Stream_Read(void *stream, void *dst, size_t count);
```

- `stream` (`param_1`): objeto/stream de origem.
- `dst` (`param_2` original, copiado para `_Dst`): buffer de destino.
- `count` (`param_3`): quantidade de bytes a ler.
- Retorno: `1` em sucesso normal; `0` quando houve fim/erro tratado com preenchimento por zero (inferência).

## Passo a passo
1. Inicializa `local_5 = 1` (sucesso) e um byte de status em `1`.
2. Se `count == 0`, retorna imediatamente.
3. Enquanto ainda houver bytes a ler (`count != 0`):
   1. Define `param_1 = count` (quantidade restante).
   2. Se o buffer interno está vazio (`stream+0x8c == 0`):
      - Se `count < capacidade interna` (`stream+0x88`) ou a flag de byte `stream+0x66` tem bit `4`:
        - Tenta encher o buffer interno:
          - `param_1 = capacidade interna`;
          - chama callback de leitura em `stream+0x34`, lendo para o buffer interno (`stream+0x84`);
          - se `flags & 0x40000`, aplica `FUN_1009373f` ao buffer interno e divide a quantidade por 2;
          - limita `param_1` à capacidade interna;
          - salva em `stream+0x8c` a quantidade disponível.
      - Caso contrário:
        - lê diretamente para `_Dst` via callback de leitura.
   3. Calcula `sVar8 = param_1`.
   4. Se houver dados no buffer interno (`stream+0x8c != 0`):
      - limita `sVar8` ao restante solicitado e à disponibilidade interna;
      - copia `sVar8` bytes de `stream+0x84 + stream+0x90` para `_Dst`;
      - decrementa `stream+0x8c`;
      - se esgotou o buffer, zera `stream+0x90`; senão avança `stream+0x90`.
   5. Se `flags & 0x80`:
      - se não `flags & 0x10`: faz XOR `0x80` byte a byte em `_Dst`;
      - se `flags & 0x10`: faz XOR `0x8000` palavra a palavra em `_Dst`, processando `sVar8 / 2` palavras.
   6. Atualiza `count -= sVar8` e `_Dst += sVar8`.
   7. Se o status da leitura for `0`:
      - se `(flags & 6) == 0`: preenche o restante com zero, zera `count`, zera disponibilidade interna e retorna `0`;
      - senão chama `FUN_1008b98c(stream, 0, 0)` (inferência: tratamento de fim/erro).
8. Retorna `local_5`.

## Globais / estrutura do stream (offsets observados)
- `+0x34`: ponteiro de função de leitura (callback).
- `+0x64` (`100`): `uint` de flags/modo.
- `+0x66`: byte de flags; bit `4` (`0x04`) influencia uso do buffer interno.
- `+0x7c`, `+0x80`: argumentos passados ao callback de leitura (inferência: handle/origem).
- `+0x84`: ponteiro para buffer interno.
- `+0x88`: capacidade do buffer interno (`size_t`).
- `+0x8c`: bytes disponíveis no buffer interno.
- `+0x90`: offset atual no buffer interno.

## Chamadas importantes
- Callback em `stream+0x34`: leitura efetiva de dados.
- `FUN_1009373f`: transformação interna do buffer lido quando `flags & 0x40000` (inferência: decodificação/conversão).
- `FUN_10076400`: cópia de memória (`memcpy`).
- `_memset`: preenchimento com zero no caso de fim/erro.
- `FUN_1008b98c`: chamada auxiliar no caminho de status zero quando `flags & 6 != 0` (inferência: tratamento de erro/fim de stream).

## Pseudocódigo limpo
```c
unsigned char Stream_Read(void *stream, void *dst, size_t count)
{
    unsigned char ok = 1;
    unsigned char status = 1;
    unsigned char *out = dst;

    if (count == 0)
        return ok;

    while (count != 0) {
        size_t request = count;

        if (*(int *)((char *)stream + 0x8c) == 0) {
            if ((int)count < (int)*(size_t *)((char *)stream + 0x88) ||
                (*(unsigned char *)((char *)stream + 0x66) & 0x04)) {

                request = *(size_t *)((char *)stream + 0x88);

                status = ((unsigned char (*)(void *, void *, void *, void *, size_t *))
                          *(void **)((char *)stream + 0x34))(
                    stream,
                    *(void **)((char *)stream + 0x7c),
                    *(void **)((char *)stream + 0x80),
                    *(void **)((char *)stream + 0x84),
                    &request);

                if (*(unsigned int *)((char *)stream + 0x64) & 0x40000) {
                    FUN_1009373f(
                        *(void **)((char *)stream + 0x84),
                        *(void **)((char *)stream + 0x84),
                        (int)request >> (2 - (((*(unsigned int *)((char *)stream + 0x64) & 0x08) != 0)),
                        *(unsigned int *)((char *)stream + 0x64));
                    request >>= 1;
                }

                if ((int)*(size_t *)((char *)stream + 0x88) < (int)request)
                    request = *(size_t *)((char *)stream + 0x88);

                *(size_t *)((char *)stream + 0x8c) = request;
            } else {
                status = ((unsigned char (*)(void *, void *, void *, void *, size_t *))
                          *(void **)((char *)stream + 0x34))(
                    stream,
                    *(void **)((char *)stream + 0x7c),
                    *(void **)((char *)stream + 0x80),
                    out,
                    &request);
            }
        }

        size_t chunk = request;

        if (*(int *)((char *)stream + 0x8c) != 0) {
            if ((int)count < (int)chunk)
                chunk = count;
            if ((int)*(size_t *)((char *)stream + 0x8c) < (int)chunk)
                chunk = *(size_t *)((char *)stream + 0x8c);

            FUN_10076400(
                out,
                *(int *)((char *)stream + 0x84) + *(int *)((char *)stream + 0x90),
                chunk);

            *(size_t *)((char *)stream + 0x8c) -= chunk;
            if (*(size_t *)((char *)stream + 0x8c) == 0)
                *(int *)((char *)stream + 0x90) = 0;
            else
                *(int *)((char *)stream + 0x90) += chunk;
        }

        if (*(unsigned int *)((char *)stream + 0x64) & 0x80) {
            if (!(*(unsigned int *)((char *)stream + 0x64) & 0x10)) {
                for (size_t i = 0; i < chunk; i++)
                    out[i] ^= 0x80;
            } else {
                size_t words = chunk >> 1;
                unsigned short *p = (unsigned short *)out;
                for (size_t i = 0; i < words; i++)
                    p[i] ^= 0x8000;
            }
        }

        count -= chunk;
        out += chunk;

        if (status == 0) {
            if ((*(unsigned int *)((char *)stream + 0x64) & 0x06) == 0) {
                _memset(out, 0, count);
                count = 0;
                *(size_t *)((char *)stream + 0x8c) = 0;
                ok = 0;
            } else {
                FUN_1008b98c(stream, 0, 0);
            }
        }
    }

    return ok;
}
```