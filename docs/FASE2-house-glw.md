# Fase 2 — primeira leitura estrutural de house.glw (BBB)

Leitura estática em 2027-01-02, exclusivamente do exemplar externo
`~/workspace/bbb-3d/installed/app/gfx/scene/house.glw`. Nenhum asset foi
copiado, convertido ou renderizado. Casa não foi examinada nesta etapa.
Este documento inicia **L05** do [inventário](FASE2-inventario.md);
não especifica ainda um carregador de cena completo.

Identidade: **47.744 bytes**, SHA-256
`89ab4bcc9f4a55e100fe4d02e412bbfc253e361c3953baaa1549d50916136c0e`.

## G01 — envelope e limites confirmados nos bytes

Um registro de chunk nos níveis verificados tem quatro bytes ASCII de tag,
`u32le` de comprimento do payload e esse número de bytes. O comprimento
exclui os oito bytes do cabeçalho. Os offsets abaixo são físicos,
hexadecimais, e os finais são exclusivos. Não há alinhamento adicional
entre os chunks destes níveis.

| Tag / campo | Cabeçalho | Início do payload | Bytes do payload | Final |
| --- | --- | --- | ---: | --- |
| `GLWF` | `0x0000` | `0x0008` | 47.736 | `0xba80` |
| Palavra inicial `u32le = 100` | — | `0x0008` | 4 | `0x000c` |
| `ENVI` | `0x000c` | `0x0014` | 99 | `0x0077` |
| `MSHS` | `0x0077` | `0x007f` | 11.662 | `0x2e0d` |
| `ENTS` | `0x2e0d` | `0x2e15` | 35.947 | `0xba80` |

A palavra 100 pode ser uma versão (**inferência**); somente seu valor e
posição foram demonstrados. Os três chunks consomem exatamente o trecho
após essa palavra. As antigas leituras `MESHX`/`MESHf` misturavam a tag
`MESH` com o primeiro byte do comprimento: `58 00 00 00` = 88 e
`66 00 00 00` = 102 nos dois primeiros registros.

## G02 — subdivisão ENVI e interpretações limitadas

`ENVI` contém exatamente quatro chunks e termina sem sobras em `0x77`.
As interpretações abaixo como floats IEEE-754 little-endian são leituras
numéricas possíveis, não prova do significado dos campos.

| Tag | Cabeçalho / payload / final | Comprimento | Leitura dos bytes do payload |
| --- | --- | ---: | --- |
| `AMBL` | `0x14` / `0x1c` / `0x28` | 12 | Três `f32le`: 110, 110, 110. |
| `SKYB` | `0x28` / `0x30` / `0x3e` | 14 | `u8=1`; string ASCII NUL `sky\`; dois `f32le`: 50, 0. |
| `CAME` | `0x3e` / `0x46` / `0x5a` | 20 | Cinco `f32le`: 0, 0, 0, aproximadamente 0,2, 300. |
| `FOGP` | `0x5a` / `0x62` / `0x77` | 21 | `u8=0`; cinco `f32le`: 0, 0, 0, 100, 200. |

**Inferências abertas:** `AMBL` sugere luz ambiente RGB; `SKYB`, céu;
`CAME`, parâmetros de câmera; `FOGP`, neblina. O nome da tag e os números
não demonstram unidades, flags, ordem dos parâmetros ou o momento da
aplicação. Não impor um significado como plano próximo/distante sem
conferir o consumidor.

## G03 — registros MESH e ENTI

`MSHS` contém **111 chunks `MESH`** consecutivos e `ENTS` contém
**181 chunks `ENTI`**, ambos sem sobras ou ultrapassagens de limites.
Cada payload desses registros admite duas strings ASCII terminadas em
NUL, seguidas de bytes ainda não especificados.

Nos `MESH`, há 111 primeiras strings distintas e 69 segundas strings
distintas. Exemplos observados, sem extração dos arquivos referenciados:

| Primeira string | Segunda string | Bytes restantes no registro |
| --- | --- | ---: |
| `mesh` | `casa_BBB.b3d` | 70 |
| `mesh001` | `moveis\armchair_red.b3d` | 70 |
| `mesh003` | `moveis\tank.b3d` | 70 |

Os comprimentos das caudas `MESH` são 70 (100 registros), 81 (1), 89 (1),
90 (6), 92 (2) e 93 (1). Portanto, não tratar todo o payload como estrutura
de tamanho fixo, nem presumir uma malha exclusiva por nome de asset.

Nos `ENTI`, as primeiras strings são 181 nomes distintos. As segundas
strings assumem 111 valores distintos, e seu conjunto coincide com o das
primeiras strings dos `MESH`: **nenhuma referência textual sem par** neste
exemplar. Isso comprova uma correspondência textual; sua resolução no
runtime ainda depende de L05-R.

| Primeira string ENTI | Segunda string | Bytes restantes no registro |
| --- | --- | ---: |
| `casa` | `mesh` | 167 |
| `conf_chair` | `mesh001` | 171 |
| `tank` | `mesh003` | 166 |

As caudas `ENTI` variam de 147 a 514 bytes. No primeiro registro aparecem
as sequências `EFRM`, `EANM`, `EKFR`, `EFDS`, `EFLD`, além das strings
`class` e `house`. Aqui são apenas observações de bytes: os níveis
internos, as transformações e os campos de propriedades não foram
integralmente percorridos. Não contar toda ocorrência ASCII de uma tag
como um chunk válido.

## Reprodução somente de leitura

Executar da raiz deste repositório. Este verificador não depende dos
assets históricos dentro de `data/` e não escreve arquivos.

```sh
python3 -B - <<'PY'
from pathlib import Path
from collections import Counter
import hashlib
import struct

p = Path.home() / 'workspace/bbb-3d/installed/app/gfx/scene/house.glw'
b = p.read_bytes()
assert len(b) == 47744
assert hashlib.sha256(b).hexdigest() == '89ab4bcc9f4a55e100fe4d02e412bbfc253e361c3953baaa1549d50916136c0e'

def u32(pos):
    return struct.unpack_from('<I', b, pos)[0]

def chunks(pos, end):
    rows = []
    while pos < end:
        assert pos + 8 <= end
        tag = b[pos:pos + 4].decode('ascii')
        stop = pos + 8 + u32(pos + 4)
        assert stop <= end
        rows.append((tag, pos, pos + 8, stop))
        pos = stop
    assert pos == end
    return rows

def strings(row):
    _, _, pos, end = row
    result = []
    for _ in range(2):
        stop = b.index(0, pos, end)
        result.append(b[pos:stop].decode('ascii'))
        pos = stop + 1
    return (*result, end - pos)

assert b[:4] == b'GLWF' and u32(4) == len(b) - 8
assert u32(8) == 100
top = chunks(12, len(b))
assert [r[0] for r in top] == ['ENVI', 'MSHS', 'ENTS']
for tag, pos, start, end in top:
    children = chunks(start, end)
    print(tag, hex(pos), end - start, dict(Counter(r[0] for r in children)))
env = chunks(top[0][2], top[0][3])
assert [r[0] for r in env] == ['AMBL', 'SKYB', 'CAME', 'FOGP']
meshes = chunks(top[1][2], top[1][3])
entities = chunks(top[2][2], top[2][3])
assert len(meshes) == 111 and all(r[0] == 'MESH' for r in meshes)
assert len(entities) == 181 and all(r[0] == 'ENTI' for r in entities)
m = [strings(r) for r in meshes]
e = [strings(r) for r in entities]
assert len({r[0] for r in m}) == 111
assert len({r[1] for r in m}) == 69
assert len({r[0] for r in e}) == 181
assert {r[1] for r in e} == {r[0] for r in m}
print('GLW CHECK OK: 111 MESH; 181 ENTI; 69 referencias de asset distintas')
PY
```

## Lacunas e ligação com o módulo

- **L05-V:** demonstrar o significado de 100, variantes de arquivo,
  obrigatoriedade/ordem de chunks e comportamento com tags desconhecidas.
- **L05-E:** confirmar tipos, unidades e aplicação dos campos `ENVI`.
- **L05-M:** especificar as caudas `MESH`, os tipos de recursos e opções
  de material/iluminação. A presença de nomes `.b3d` não valida um importador.
- **L05-R:** recuperar a resolução dos nomes e caminhos, regras de caixa,
  duplicatas e referências a recursos ausentes.
- **L05-T:** especificar os níveis internos `ENTI`, propriedades,
  transformações, hierarquia e animação; confirmar eixos, ordem e unidades.

O [catálogo de símbolos](FASE2-simbolos.md) fornece as entradas BBB
`_floadglworld` em `M+0xf3a0`, `_freadglwchunks` em `M+0xff90`,
`_freadglwmesh` em `M+0x10d20`, `_freadglwentity` em `M+0x117c0` e
`_freadglwframe` em `M+0x12e50`. A atribuição dessas funções aos registros
acima é **inferência pelos nomes**, até examinar seus corpos (L01-C).

Rodou a auditoria estrutural de bytes e das correspondências textuais.
Não rodaram carregamento de modelos, leitura dos assets referenciados,
aplicação de luzes/transformações ou visualizador. Nenhum código jogável
foi implementado nesta etapa.
