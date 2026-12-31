# Relatório de tradução — `FUN_1003afd0`

## Nome provável (inferência)
`RemoverEntidadeDaCena` / `FreeEntity` (inferência): rotina de desvinculação/remoção de uma entidade e de recursos associados de um contêiner/gerenciador (`param_1`).

## Assinatura
```c
int __thiscall FUN_1003afd0(void *this, int *entidade);
```
- `this` (`param_1`): gerenciador/cena/contêiner que mantém listas encadeadas de entidades e recursos.
- `entidade` (`param_2`): ponteiro para objeto com vtable; representa a entidade a ser removida.
- Retorno: `0` se o objeto inicial não for encontrado; `1` ao final.

## Passo a passo
1. Converte/obtém informações do handle/objeto a partir de `&entidade` em `local_10`/`local_c`.
2. Tenta obter um ponteiro de objeto em `local_1c`; se for nulo, retorna `0`.
3. Obtém um identificador em `local_14`.
4. Substitui `local_1c` pelo resultado da chamada virtual no offset `+0x08` da entidade.
5. Se esse ponteiro for válido:
   - Cria/processa um auxiliar (`FUN_100475c0`, `FUN_1003d7b0`).
   - Converte/obtém outro handle em `uStack_8`/`uStack_4`.
   - Zera `local_14` e obtém um valor via `FUN_1003f8b0`.
   - Atualiza `local_10`/`local_c` via `FUN_1000f850`.
   - Se `local_1c[0x44]` for diferente de zero, percorre a lista em `this+0x4c` e remove nós cujo payload (`nó[2]`) seja igual a `local_1c`.
   - Percorre a lista em `this+0x04` e remove nós cujo payload seja igual a `local_1c`.
6. Chama o método virtual no offset `+0x10` da entidade:
   - Se retornar valor não nulo, chama `FUN_10050ad0(0)`.
7. Chama o método virtual no offset `+0x0c`:
   - Se retornar valor não nulo, percorre a lista em `this+0x10`; para nós com payload igual ao valor, aloca/obtém um nó via `FUN_10046330` e remove o nó apontado por `*nó`.
8. Chama o método virtual no offset `+0x14`:
   - Se retornar valor não nulo, faz o mesmo processo na lista em `this+0x1c`.
9. Chama o método virtual no offset `+0x18`:
   - Se retornar valor não nulo, inicializa iterador com `FUN_10036ea0` e faz o mesmo processo na lista em `this+0x34`.
10. Chama o método virtual no offset `+0x1c` e armazena em `local_14`:
    - Se não for zero, chama `FUN_1003d5a0(&local_14)`.
11. Retorna `1`.

## Globais / estruturas e offsets observados
- `param_1 + 0x04`: lista encadeada de entidades/objetos.
- `param_1 + 0x10`: lista encadeada de recursos do tipo associado ao método virtual `+0x0c`.
- `param_1 + 0x1c`: lista encadeada de recursos do tipo associado ao método virtual `+0x14`.
- `param_1 + 0x34`: lista encadeada de recursos do tipo associado ao método virtual `+0x18`.
- `param_1 + 0x4c`: lista encadeada de recursos do tipo associado ao método virtual `+0x08`.
- `local_1c[0x44]`: campo no offset `0x110` bytes do objeto (`0x44 * 4`), usado como condição para limpar a lista em `param_1 + 0x4c`.
- Nós de lista: `nó[0]` = próximo/iterador, `nó[2]` = payload/objeto associado.
- Vtable da entidade:
  - `+0x08`: retorna ponteiro usado nas remoções das listas `+0x4c` e `+0x04`.
  - `+0x0c`: retorna identificador de recurso para a lista `+0x10`.
  - `+0x10`: retorna valor que, se não nulo, dispara `FUN_10050ad0(0)`.
  - `+0x14`: retorna identificador de recurso para a lista `+0x1c`.
  - `+0x18`: retorna identificador de recurso para a lista `+0x34`.
  - `+0x1c`: retorna valor final passado a `FUN_1003d5a0`.

## Chamadas importantes
- `FUN_1003e2e0`: inicializa dados de handle/objeto a partir de `&entidade`.
- `FUN_1003f850`: obtém ponteiro de objeto.
- `FUN_1000ce8b`: obtém identificador associado.
- `FUN_100475c0`, `FUN_1003d7b0`, `FUN_1003e7c0`, `FUN_1003f8b0`, `FUN_1000f850`: processamento auxiliar de handle/objeto.
- `FUN_1003dec0`: remove nó de lista encadeada.
- `FUN_10050ad0`: chamada condicional com argumento `0`.
- `FUN_10046330`: aloca/obtém nó auxiliar.
- `FUN_10036ea0`: inicializa iterador para a lista em `param_1 + 0x34`.
- `FUN_1003d5a0`: processa/libera o valor retornado pelo método virtual `+0x1c`.

## Pseudocódigo limpo
```c
int __thiscall FUN_1003afd0(void *cena, int *entidade)
{
    HandleInfo h;
    int id;
    void *obj = NULL;

    FUN_1003e2e0(&h, &entidade);
    FUN_1003f850(h.a, h.b, &obj);
    FUN_1000ce8b(&id, h.a, h.b);

    if (obj == NULL)
        return 0;

    obj = entidade->vt[2](); // método virtual +0x08

    if (obj != NULL) {
        int aux = FUN_100475c0();
        if (aux != 0) {
            FUN_1003d7b0(&aux);
            HandleInfo h2;
            FUN_1003e7c0(&h2, &obj);
            id = 0;
            FUN_1003f8b0(h2.a, h2.b, &id);
            FUN_1000f850(&h, h2.a, h2.b);
        }

        if (obj[0x44] != 0) {
            Node *n = cena->lista_0x4c->next;
            while (n != cena->lista_0x4c) {
                if (n->payload == obj) {
                    Node *prox = n->next;
                    FUN_1003dec0(&h, n);
                    n = prox;
                } else {
                    n = n->next;
                }
            }
        }

        Node *n = cena->lista_0x04->next;
        while (n != cena->lista_0x04) {
            if (n->payload == obj) {
                Node *prox = n->next;
                FUN_1003dec0(&h, n);
                n = prox;
            } else {
                n = n->next;
            }
        }
    }

    int r = entidade->vt[4](); // método virtual +0x10
    if (r != 0)
        FUN_10050ad0(0);

    r = entidade->vt[3](); // método virtual +0x0c
    if (r != 0) {
        Node *n = cena->lista_0x10->next;
        while (n != cena->lista_0x10) {
            if (n->payload == r) {
                Node **tmp = FUN_10046330(&h, 0);
                FUN_1003dec0(&id, *tmp);
            } else {
                n = n->next;
            }
        }
    }

    r = entidade->vt[5](); // método virtual +0x14
    if (r != 0) {
        Node *n = cena->lista_0x1c->next;
        while (n != cena->lista_0x1c) {
            if (n->payload == r) {
                Node **tmp = FUN_10046330(&h, 0);
                FUN_1003dec0(&id, *tmp);
            } else {
                n = n->next;
            }
        }
    }

    r = entidade->vt[6](); // método virtual +0x18
    if (r != 0) {
        Node *n;
        FUN_10036ea0(&n);
        while (n != cena->lista_0x34) {
            if (n->payload == r) {
                Node **tmp = FUN_10046330(&h, 0);
                FUN_1003dec0(&id, *tmp);
            } else {
                n = n->next;
            }
        }
    }

    id = entidade->vt[7](); // método virtual +0x1c
    if (id != 0)
        FUN_1003d5a0(&id);

    return 1;
}
```