# Relatório Casa dos Artistas (Blitz3D) — digest-20

Baseado exclusivamente em `docs/wave4/data/digest-20.txt` (12 funções decompiladas). Sem strings visíveis em nenhuma entrada; classificações são inferências a partir de assinaturas, chamadas e padrões de acesso a estado global/buffers.

## 1. `FUN_100d0309` (0x100d0309, size=1457)
- **Provável função:** rotina numérica pesada (muitos inteiros, `longlong`/`uint`) com bloco inalcançável removido; auto-recursão. Sem chamadas externas além de si mesma.
- **Sistema:** utilidade/runtime (cálculo/transformação numérica), não identificável como rede/GUI por ausência de strings e chamadas a subsistemas.

## 2. `FUN_100d1430` (0x100d1430, size=1046)
- **Provável função:** decodificação/processamento de dados com parâmetros mistos (`uint`, `short*`, vários ponteiros em stack) e múltiplas sub-rotinas internas (`FUN_100d1220`, `FUN_100d13b0`, etc.) e `FUN_100a7530`/`FUN_100c72e6`.
- **Sistema:** rede (manipulação de pacote/buffer de comunicação), inferido pela quantidade de ponteiros de saída e encadeamento de parsers internos.

## 3. `FUN_100d1850` (0x100d1850, size=984)
- **Provável função:** orquestração que chama `FUN_100d1430` (decodificador) e outras rotinas de processamento (`FUN_100c5f98`, `FUN_100c6baa`, `FUN_100c6c47`, `FUN_100c6c90`, `FUN_100c6dfb`, `FUN_100d2ed8`), com vários locais `uint`/`int`.
- **Sistema:** rede (continuação/tratamento de mensagens recebidas).

## 4. `FUN_100cdb38` (0x100cdb38, size=886)
- **Provável função:** cálculo com ponto flutuante (`double`, `float10`) e acesso ao estado global `PTR_DAT_1011b8c4 + 0x30`; auto-recursão e chamadas a `FUN_100cf1bf`, `FUN_100d6b32/3e`, `FUN_100e8450`.
- **Sistema:** cena/avatar (interpolação/posicionamento físico), inferido pelo uso de floats e estado global; incerteza alta.

## 5. `FUN_100d4be1` (0x100d4be1, size=850)
- **Provável função:** leitura/parsing de buffer com array local de 2034 bytes e bytes individuais (`local_830`, `local_82f`); chamadas a `FUN_100d485f`, `FUN_100d4f33`, `FUN_100d4f5a`.
- **Sistema:** rede ou runtime/IO (desempacotamento de dados), não distinguível sem strings.

## 6. `FUN_100cf321` (0x100cf321, size=846)
- **Provável função:** inicialização/atualização de estado de dispositivo/entrada: testa `PTR_DAT_1011b8c4 + 0xad8`, zera flags `0x50/0x51/0x52`, chama `FUN_100e8a60`/`FUN_100e8a8f` (provável captura de input) e `FUN_100e8abc`.
- **Sistema:** GUI/runtime (input/controle), inferido pelo padrão de flags e chamadas a rotinas `0xe8xxx`.

## 7. `FUN_100cee13` (0x100cee13, size=719)
- **Provável função:** cálculo de divisão de dimensões (`*(+0x40) / *(+0x48)`) e uso de `+0x30` do estado global, com float; chamadas a `FUN_100cea24`/`FUN_100cea36`.
- **Sistema:** GUI (layout/posicionamento) ou cena (câmera/viewport), incerto.

## 8. `FUN_100d3628` (0x100d3628, size=686)
- **Provável função:** processamento com buffer local de 520 bytes e chamadas a `FUN_100d1c44` (provável comparação de string/extensão), `FUN_100d25e1`, `FUN_100d2588`, `FUN_100d2ed8`, `FUN_100d3156`, `FUN_100d34f6`, `FUN_10099c40`.
- **Sistema:** rede (parsing de URL/nome de arquivo) ou runtime/IO.

## 9. `FUN_100d1eaf` (0x100d1eaf, size=612)
- **Provável função:** verificação de extensão/protocolo: `_strlen(param_2)`, compara últimos 4 caracteres com tabela `DAT_10111cd0`, e testa prefixo `http://` (`s_http____1011ba94`); chama `FUN_100d1d6c` (comparador) e `FUN_100d2113`.
- **Sistema:** rede (validação de URL/HTTP).

## 10. `FUN_100d2c9f` (0x100d2c9f, size=569)
- **Provável função:** leitura de stream/buffer: multiplica `param_2 * param_3`, trata flags em `*param_4 & 0xf` (modos 0/1) e limites (`param_4[5]`), chamando `FUN_1009cac9` (provável fread) e `FUN_10099c40`.
- **Sistema:** runtime/IO (leitura de arquivo/stream), possivelmente rede.

## 11. `FUN_100cfa1d` (0x100cfa1d, size=563)
- **Provável função:** processamento de objeto com campos em `param_1` (`+0x124` flags com bits `0x40`/`0x4000000`, `+0x10c`, `+0x120`, `+0x178`); auto-recursão e chamada a `FUN_100d25e1`.
- **Sistema:** cena/render (manipulação de vértices/texturas/buffers gráficos), inferido pelos offsets e flags.

## 12. `FUN_100cfc50` (0x100cfc50, size=532)
- **Provável função:** conversão/cópia de dados (pixels/vertices) entre `undefined2*` com parâmetros de dimensão (`param_4`, `param_5`), condicionada a flags `0x4000000`/`0x10` e campos `+0x10c`, `+0x120`, `+0x178`; chama `FUN_100c6e6a` e `FUN_100d2588`.
- **Sistema:** cena/render (processamento gráfico), inferido pelos offsets e tipos de ponteiro.

## Observações
- Nenhuma função possui strings no digest, portanto as classificações são probabilísticas.
- Funções de rede mais sustentadas: `FUN_100d1430`, `FUN_100d1850`, `FUN_100d1eaf`, possivelmente `FUN_100d3628`/`FUN_100d4be1`.
- Funções de render/cena: `FUN_100cfa1d`, `FUN_100cfc50`; cálculos físicos/cena: `FUN_100cdb38`, `FUN_100cee13`.
- GUI/input: `FUN_100cf321`, `FUN_100cee13` (incerto).
- Utilidade/runtime: `FUN_100d0309`, `FUN_100d2c9f`.
