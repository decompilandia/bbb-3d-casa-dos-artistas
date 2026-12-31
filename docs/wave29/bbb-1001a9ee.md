# Relatório de tradução — `FUN_1001a9ee`

## Nome provável
**Inserção de intervalo de bytes em buffer dinâmico** (inferência: equivalente a `insert(pos, first, last)` de um `std::vector<unsigned char>`/buffer próprio).

## Assinatura provável
```cpp
void __thiscall InsertRange(
    Buffer* this,          // param_1
    unsigned char* pos,    // param_2
    const unsigned char* first, // param_3
    const unsigned char* last  // param_4
);
```

## Parâmetros
- `param_1` (`this`): ponteiro para estrutura de buffer dinâmico.
- `param_2`: posição de inserção dentro do buffer (`pos`).
- `param_3`: início do intervalo fonte (`first`).
- `param_4`: fim do intervalo fonte (`last`), exclusivo.

## Estrutura/offsets inferidos
- `this + 0x04`: ponteiro para início do buffer (`begin`).
- `this + 0x08`: ponteiro para fim lógico (`end`).
- `this + 0x0C`: ponteiro para fim da capacidade (`capacity_end`).

## Comportamento passo a passo
1. Calcula `n = last - first`, quantidade de bytes a inserir.
2. Se a capacidade restante for insuficiente:
   - Calcula tamanho usado (`end - begin`), ou `0` se `begin == NULL`.
   - Define crescimento:
     - se `begin == NULL` ou `usado <= n`: crescimento = `n`;
     - caso contrário: crescimento = `usado`.
   - Nova capacidade = `usado + crescimento`.
   - Aloca novo buffer com `operator_new`.
   - Copia prefixo `[begin, pos)`.
   - Copia fonte `[first, last)` para a posição de inserção.
   - Copia sufixo `[pos, end)`.
   - Libera buffer antigo via `FUN_10069565`.
   - Atualiza `begin`, `end` e `capacity_end`.
3. Se houver capacidade suficiente:
   - Se `end - pos < n`:
     - Desloca sufixo para a direita.
     - Copia parte final da fonte para o final antigo.
     - Copia parte inicial da fonte para `[pos, end)`.
   - Caso contrário:
     - Se `n == 0`, retorna.
     - Desloca os últimos `n` bytes do sufixo.
     - Desloca o restante do sufixo para a direita, de trás para frente.
     - Copia a fonte para `[pos, pos + n)`.
   - Incrementa `end` em `n`.

## Chamadas importantes
- `operator_new`: alocação do novo buffer (inferência: alocação bruta).
- `FUN_10069565`: liberação do buffer antigo (inferência: `delete[]`/`free`).

## Pseudocódigo limpo
```cpp
struct DynBuffer {
    unsigned char* begin;     // +0x04
    unsigned char* end;       // +0x08
    unsigned char* capacity;  // +0x0C
};

void InsertRange(DynBuffer* self,
                 unsigned char* pos,
                 const unsigned char* first,
                 const unsigned char* last)
{
    size_t n = last - first;
    unsigned char* old_end = self->end;

    // Capacidade insuficiente: realocar
    if ((size_t)(self->capacity - old_end) < n) {
        size_t used = self->begin ? (old_end - self->begin) : 0;
        size_t growth = (self->begin == nullptr || used <= n) ? n : used;
        size_t new_size = used + growth;
        if ((int)new_size < 0) new_size = 0;

        unsigned char* new_buf = (unsigned char*)operator_new(new_size);

        // prefixo
        unsigned char* dst = new_buf;
        for (unsigned char* p = self->begin; p != pos; ++p, ++dst)
            if (dst) *dst = *p;

        // fonte
        if (first != last) {
            ptrdiff_t src_offset = first - dst;
            do {
                if (dst) *dst = dst[src_offset];
                ++dst;
            } while (dst + src_offset != last);
        }

        // sufixo
        if (pos != old_end) {
            ptrdiff_t src_offset = pos - dst;
            do {
                if (dst) *dst = dst[src_offset];
                ++dst;
            } while (dst + src_offset != old_end);
        }

        FUN_10069565(self->begin);

        self->capacity = new_buf + new_size;
        size_t old_used = self->begin ? (old_end - self->begin) : 0;
        self->begin = new_buf;
        self->end = new_buf + old_used + n;
        return;
    }

    // Capacidade suficiente
    if ((size_t)(old_end - pos) < n) {
        // desloca sufixo para a direita
        unsigned char* dst = pos + n;
        unsigned char* src = pos;
        while (src != old_end) {
            if (dst) *dst = *src;
            ++dst; ++src;
        }

        // copia cauda da fonte para o final antigo
        unsigned char* src2 = first + (old_end - pos);
        unsigned char* dst2 = old_end;
        while (src2 != last) {
            if (dst2) *dst2 = *src2;
            ++dst2; ++src2;
        }

        // copia cabeça da fonte para [pos, old_end)
        ptrdiff_t offset = pos - first;
        while (first != src2) {
            first[offset] = *first;
            ++first;
        }
    } else {
        if (n == 0) return;

        // desloca os últimos n bytes
        unsigned char* dst = old_end;
        for (unsigned char* src = old_end - n; src != old_end; ++src, ++dst)
            if (dst) *dst = *src;

        // desloca o restante do sufixo para a direita, de trás para frente
        unsigned char* src = old_end - n;
        unsigned char* dst2 = old_end;
        while (pos != src) {
            --src;
            --dst2;
            *dst2 = src[-1]; // equivalente ao deslocamento observado
        }

        // copia fonte para pos
        ptrdiff_t offset = pos - first;
        while (first != last) {
            first[offset] = *first;
            ++first;
        }
    }

    self->end = old_end + n;
}
```