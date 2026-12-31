# Relatório de função decompilada

## Nome provável
`FUN_1009db0a` → provavelmente **atualizador de oscilador/onda** (inferência), possivelmente aplicado a um objeto de efeito (wave/oscilação) associado a uma entidade/alvo.

## Assinatura provável
```c
void AtualizarOscilador(void *oscilador);
```
- `param_1`: ponteiro para estrutura do oscilador/efeito (inferência).

## Parâmetros
| Parâmetro | Tipo provável | Descrição |
|---|---|---|
| `param_1` | `void *` / estrutura de efeito | Objeto que contém fase, velocidade, amplitude, modo e ponteiro para alvo. |

## Passo a passo
1. Lê a fase atual em `param_1 + 0x42` como byte.
2. Lê o ponteiro do alvo em `param_1 + 0x08`.
3. Lê o modo em `param_1 + 0x62`, usando apenas os 2 bits baixos (`& 3`).
4. Calcula um valor base `uVar5` conforme o modo:
   - modo `0`: consulta tabela global `DAT_100ef4cc`, indexada por `fase & 0x1f`;
   - modo `1`: gera rampa/serra: `(fase & 0x1f) * 8`, ou, se a fase for negativa, `(fase & 0x1f) * -8 - 1`, armazenado como byte;
   - modo `2`: valor constante `0xff`;
   - modo `3`: valor aleatório `rand() & 0xff`;
   - outro: `0`.
5. Escala o valor pela amplitude em `param_1 + 0x44`: `(amplitude * valor) >> 5`.
6. Alinha o resultado para múltiplo de 4 com `& 0xfffffffc`.
7. Se a fase for negativa, nega o resultado.
8. Escreve o resultado em `alvo + 0x2c`.
9. Avança a fase: `fase += velocidade` (`param_1 + 0x43`).
10. Se a fase ultrapassar `0x1f`, subtrai `0x40`, mantendo faixa cíclica (inferência).
11. Marca o alvo como alterado: `alvo + 0x18 |= 1`.

## Globais e estruturas (offsets)

### Estrutura do oscilador (`param_1`)
| Offset | Tipo | Uso |
|---|---|---|
| `+0x08` | `int` / ponteiro | Ponteiro para objeto/alvo afetado. |
| `+0x42` | `signed char` / `byte` | Fase atual do oscilador. |
| `+0x43` | `signed char` / `byte` | Incremento/velocidade da fase. |
| `+0x44` | `byte` | Amplitude/escala do valor gerado. |
| `+0x62` | `byte` | Modo de geração, usando bits `0..1`. |

### Estrutura do alvo (`iVar3 = *(param_1 + 0x08)`)
| Offset | Tipo | Uso |
|---|---|---|
| `+0x18` | `byte` | Flags; bit 0 é ativado (`|= 1`) para indicar alteração (inferência). |
| `+0x2c` | `uint` | Valor calculado do oscilador é escrito aqui. |

### Global
| Símbolo | Uso |
|---|---|
| `DAT_100ef4cc` | Tabela de 32 bytes usada no modo `0`; provavelmente tabela de seno/onda (inferência). |

## Chamadas importantes
- `_rand()`: usado no modo `3` para gerar valor aleatório.
- Acesso à tabela global `DAT_100ef4cc`: usado no modo `0`.

## Pseudocódigo limpo
```c
void AtualizarOscilador(void *osc)
{
    signed char fase = *(signed char *)((char *)osc + 0x42);
    void *alvo = *(void **)((char *)osc + 0x08);
    unsigned char modo = *(unsigned char *)((char *)osc + 0x62) & 3;

    unsigned int valor;

    switch (modo) {
        case 0:
            valor = ((unsigned char *)DAT_100ef4cc)[fase & 0x1f];
            break;
        case 1: {
            unsigned char indice = fase & 0x1f;
            if (fase < 0)
                valor = (unsigned char)(indice * -8 - 1);
            else
                valor = (unsigned char)(indice * 8);
            break;
        }
        case 2:
            valor = 0xff;
            break;
        case 3:
            valor = rand() & 0xff;
            break;
        default:
            valor = 0;
            break;
    }

    unsigned char amplitude = *(unsigned char *)((char *)osc + 0x44);
    valor = (amplitude * valor) >> 5;
    valor &= 0xfffffffc; /* alinha para múltiplo de 4 */

    if (fase < 0)
        valor = -valor;

    *(unsigned int *)((char *)alvo + 0x2c) = valor;

    *(signed char *)((char *)osc + 0x42) += *(signed char *)((char *)osc + 0x43);
    if (*(signed char *)((char *)osc + 0x42) > 0x1f)
        *(signed char *)((char *)osc + 0x42) -= 0x40;

    *(unsigned char *)((char *)alvo + 0x18) |= 1;
}
```