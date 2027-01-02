#!/usr/bin/env python3
"""Audita símbolos dos módulos Blitz sem executar os jogos nem copiar binários.

Só biblioteca padrão. As entradas externas são abertas apenas para leitura.
O relatório narrativo é manual; esta ferramenta gera os catálogos anexos.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import io
import json
import re
import struct
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
GAMES = (("bbb", "bbb-3d", "bbb3d"), ("cas", "casa-dos-artistas", "casa3d"))
MARKER = '<!-- CATALOGO GERADO: python3 tools/fase2_simbolos.py -->'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def u32(data, offset):
    require(0 <= offset <= len(data) - 4, f"u32 fora dos limites: {offset:#x}")
    return struct.unpack_from("<I", data, offset)[0]


class PE:
    def __init__(self, path):
        self.data = path.read_bytes()
        d = self.data
        require(d[:2] == b"MZ", "MZ ausente")
        pe = u32(d, 0x3c)
        require(d[pe:pe + 4] == b"PE\0\0", "PE ausente")
        opt = pe + 24
        require(struct.unpack_from("<H", d, opt)[0] == 0x10b, "esperado PE32")
        self.base = u32(d, opt + 28)
        self.entry = u32(d, opt + 16)
        self.sections = []
        count = struct.unpack_from("<H", d, pe + 6)[0]
        size = struct.unpack_from("<H", d, pe + 20)[0]
        for i in range(count):
            vs, va, rs, rp = struct.unpack_from("<IIII", d, opt + size + 40 * i + 8)
            self.sections.append((va, vs, rp, rs))
        self.resource_rva = u32(d, opt + 112)
        self.export_rva = u32(d, opt + 96)

    def offset(self, rva):
        for va, _, rp, rs in self.sections:
            if va <= rva < va + rs:
                result = rp + rva - va
                require(result < len(self.data), "RVA sem bytes no arquivo")
                return result
        raise ValueError(f"RVA não mapeado: {rva:#x}")

    def string(self, va):
        start = self.offset(va - self.base)
        end = self.data.index(0, start)
        return self.data[start:end].decode("ascii")

    def resource(self, ids):
        base = self.offset(self.resource_rva)
        pos = base
        for depth, wanted in enumerate(ids):
            count = sum(struct.unpack_from("<HH", self.data, pos + 12))
            entries = [struct.unpack_from("<II", self.data, pos + 16 + 8 * i)
                       for i in range(count)]
            found = [v for k, v in entries if k == wanted]
            require(len(found) == 1, f"recurso ausente/duplicado: {ids}")
            value = found[0]
            if depth < len(ids) - 1:
                require(value >> 31, "diretório esperado")
                pos = base + (value & 0x7fffffff)
            else:
                require(not value >> 31, "folha esperada")
                rva, size, codepage, reserved = struct.unpack_from("<IIII", self.data, base + value)
                return rva, size, codepage, reserved
        raise ValueError("caminho de recurso vazio")

    def exports(self):
        pos = self.offset(self.export_rva)
        count = u32(self.data, pos + 24)
        functions = self.offset(u32(self.data, pos + 28))
        names = self.offset(u32(self.data, pos + 32))
        ordinals = self.offset(u32(self.data, pos + 36))
        result = {}
        for i in range(count):
            name = self.string(self.base + u32(self.data, names + 4 * i))
            ordinal = struct.unpack_from("<H", self.data, ordinals + 2 * i)[0]
            result[name] = self.base + u32(self.data, functions + 4 * ordinal)
        return result


def module_tables(pe):
    rva, size, _, _ = pe.resource((10, 1111, 1033))
    start = pe.offset(rva)
    end = start + size
    require(end <= len(pe.data), "recurso truncado")
    length = u32(pe.data, start)
    require(length <= size - 16, "bloco maior que recurso")
    pos = start + 4 + length
    result = {}
    for kind in ("def", "rel", "abs"):
        count_offset = pos
        count = u32(pe.data, pos)
        pos += 4
        rows = []
        for _ in range(count):
            origin = pos
            nul = pe.data.index(0, pos, end)
            name = pe.data[pos:nul].decode("ascii")
            require(name.startswith("_"), f"nome inesperado: {name!r}")
            value = u32(pe.data, nul + 1)
            require(value < length, f"{kind}: offset fora do módulo: {name}")
            require(kind == "def" or value + 4 <= length, "patch fora do módulo")
            rows.append({"name": name, "value": value, "file": origin})
            pos = nul + 5
        result[kind] = rows
        result[kind + "_count_file"] = count_offset
    require(pos == end, f"sobras no recurso: {end - pos} bytes")
    require(len({r['name'] for r in result['def']}) == len(result['def']), "definições duplicadas")
    result.update(resource_rva=rva, resource_file=start, resource_size=size,
                  module_size=length, storage_va=pe.base + rva + 4,
                  module_file=start + 4)
    return result


def command_key(signature):
    # FUN_10001680: '_' + nome interno; senão '_f' + comando em minúsculas.
    if signature.startswith("_"):
        return "_" + signature
    match = re.match(r"[^A-Za-z0-9_]?([A-Za-z][A-Za-z0-9_]*)", signature)
    require(match is not None, f"assinatura desconhecida: {signature!r}")
    return "_f" + match[1].lower()


def translations(repo):
    result = collections.defaultdict(list)
    for path in sorted((repo / "docs").glob("wave*/*.md")):
        match = re.fullmatch(r"(bbb|cas)-([0-9a-f]{8})\.md", path.name)
        if match:
            result[(match[1], int(match[2], 16))].append(path.relative_to(repo).as_posix())
    return result


def registry(pe, directory, reports, game):
    result = {}
    pattern = re.compile(r"\(\*param_1\)\(\s*([^,\n]+),\s*&?((?:FUN|LAB|DAT)_([0-9a-f]{8}))\s*\);")
    for path in sorted(directory.glob("*.c")):
        content = path.read_text()
        for match in pattern.finditer(content):
            first = re.search(r"_([0-9a-f]{8})$", match[1])
            require(first is not None, f"string sem endereço: {path.name}: {match[1]}")
            va = int(first[1], 16)
            signature = pe.string(va)
            key = command_key(signature)
            target = int(match[3], 16)
            row = dict(signature=signature, string_va=va, target=target,
                       target_label=match[2], registrar=path.stem,
                       line=content[:match.start()].count("\n") + 1,
                       body_c=(directory / f"{target:08x}.c").exists(),
                       translations=reports.get((game, target), []),
                       registrar_translations=reports.get((game, int(path.stem, 16)), []))
            require(key not in result, f"registro duplicado: {key}")
            result[key] = row
    require(len(result) > 300, "registro incompleto")
    return result


def hx(value):
    return "" if value is None else f"0x{value:x}"


def tsv(rows, fields):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fields, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def analyze(repo, originals):
    reports = translations(repo)
    all_rows, registrations, summaries = [], [], {}
    for game, folder, stem in GAMES:
        root = originals / folder
        pe = PE(root / "unpacked" / f"{stem}-unpacked.exe")
        tables = module_tables(pe)
        directory = root / "decomp"
        reg = registry(pe, directory, reports, game)
        refs = {kind: collections.defaultdict(list) for kind in ("rel", "abs")}
        for kind in refs:
            for row in tables[kind]:
                refs[kind][row['name']].append(row)
        defs = {r['name']: r for r in tables['def']}
        module_file = tables['module_file']
        for name, definition in defs.items():
            pos = module_file + definition['value']
            if name.startswith('_f'):
                require(pe.data[pos:pos + 4] == bytes.fromhex('53 56 57 55'),
                        f'prólogo _f inesperado: {game}/{name}')
            elif name.startswith('_tt'):
                require(u32(pe.data, pos) == 5, f'tag _tt inesperada: {game}/{name}')
        names = set(defs) | set(refs['rel']) | set(refs['abs'])
        undefined = names - set(defs)
        require(undefined <= reg.keys(), f"imports sem registro: {sorted(undefined - reg.keys())}")
        historical_path = repo / "docs/wave4/data" / f"globals-{'bbb' if game == 'bbb' else 'casa'}.txt"
        historical = dict(line.split() for line in historical_path.read_text().splitlines())
        historical_counts = collections.Counter()
        # Verifica o inventário _f existente; não conta suas strings como definições.
        inv = repo / "docs/wave1/data" / f"funcs-{'bbb' if game == 'bbb' else 'casa'}.txt"
        require(set(inv.read_text().splitlines()) == {n for n in names if n.startswith('_f')},
                f"inventário _f diverge: {game}")
        for key, value in historical.items():
            number = int(value, 16)
            if key in defs and defs[key]['value'] == number:
                status = 'def'
            elif any(r['value'] == number for kind in refs for r in refs[kind].get(key, [])):
                status = 'patch'
            else:
                status = 'fora_das_tabelas'
            historical_counts[status] += 1
        for key in sorted(names):
            definition = defs.get(key)
            imported = definition is None
            native = reg.get(key) if imported else None
            offset = definition['value'] if definition else None
            numeric = bool(re.match(r'^_\d', key))
            if key.startswith('_f'):
                family = '_f'
            elif key.startswith('_tt'):
                family = '_tt'
            elif numeric:
                family = 'rotulo_numerico'
            else:
                family = 'outro'
            if definition:
                domain = 'modulo_funcao' if family == '_f' else 'modulo_dado_ou_rotulo'
                target = tables['storage_va'] + offset
                body_c = (directory / f'{target:08x}.c').exists()
                trans = reports.get((game, target), [])
                evidence = f"def@{definition['file']:#x};E01/E02"
                gap = 'L01-C:corpo_modulo_nao_exportado' if family == '_f' else 'L01-T:tipo_extensao_nao_demonstrados'
            else:
                domain = 'runtime_dado' if native['target_label'].startswith('DAT_') and key.endswith('Type') else 'runtime_handler'
                target = native['target']
                body_c = native['body_c']
                trans = native['translations']
                evidence = f"{native['registrar']}.c:{native['line']};string@{native['string_va']:#x};E03"
                gap = ('dado_sem_corpo' if domain == 'runtime_dado' else
                       '' if body_c and trans else 'L02-H:handler_sem_exportacao_C_exata')
            all_rows.append(dict(jogo=game, simbolo=key, familia=family, dominio=domain,
                definicao_M=hx(offset), definicao_arquivo=hx(definition['file']) if definition else '',
                destino_VA_armazenamento_ou_runtime=hx(target),
                destino_arquivo=hx(pe.offset(target - pe.base)),
                corpo_C=int(body_c), traducao=';'.join(trans),
                evidencia=evidence, lacuna=gap,
                patches_rel=','.join(hx(r['value']) for r in refs['rel'].get(key, [])),
                patches_abs=','.join(hx(r['value']) for r in refs['abs'].get(key, [])),
                historico=historical.get(key, '')))
        for key, value in sorted(reg.items()):
            registrations.append(dict(jogo=game, simbolo=key, assinatura=value['signature'],
                string_VA=hx(value['string_va']), destino_VA=hx(value['target']),
                registro_C=f"{value['registrar']}.c:{value['line']}",
                traducao_registro=';'.join(value['registrar_translations']),
                corpo_C=int(value['body_c']), traducao=';'.join(value['translations']),
                referenciado=int(key in undefined), sombreado_pelo_modulo=int(key in defs)))
        rows = [r for r in all_rows if r['jogo'] == game]
        funcs = [r for r in rows if r['familia'] == '_f']
        named = [r for r in rows if r['familia'] != 'rotulo_numerico']
        summaries[game] = dict(
            sha256=hashlib.sha256(pe.data).hexdigest(), image_base=hx(pe.base),
            pe_entry=hx(pe.base + pe.entry), pe_exports={k: hx(v) for k,v in pe.exports().items()},
            resource_rva=hx(tables['resource_rva']), resource_file=hx(tables['resource_file']),
            resource_size=tables['resource_size'], module_size=tables['module_size'],
            storage_va=hx(tables['storage_va']), module_file=hx(tables['module_file']),
            tables={k: dict(count=len(tables[k]), count_file=hx(tables[k + '_count_file'])) for k in ('def','rel','abs')},
            symbols=len(names), named=len(named), numeric_labels=len(rows)-len(named),
            definitions=len(defs), undefined=len(undefined), unresolved_imports=0,
            families=dict(collections.Counter(r['familia'] for r in rows)),
            functions=len(funcs), module_functions=sum(r['dominio']=='modulo_funcao' for r in funcs),
            function_bodies_C=sum(r['corpo_C'] for r in funcs),
            function_without_body_C=sum(not r['corpo_C'] for r in funcs),
            named_bodies_C=sum(r['corpo_C'] for r in named),
            module_bodies_C=sum(r['corpo_C'] for r in named if r['dominio'].startswith('modulo')),
            all_bodies_C=sum(r['corpo_C'] for r in rows),
            registrations=len(reg), exports_C=len(list(directory.glob('*.c'))),
            historical=dict(historical_counts), historical_total=len(historical),
            function_prologues_verified=sum(n.startswith('_f') for n in defs),
            type_tags_5_verified=sum(n.startswith('_tt') for n in defs),
            historical_names_absent=sorted(set(historical)-names))
    return all_rows, registrations, summaries


def md_link(path):
    return f"[{Path(path).parent.name}/{Path(path).name}]({path.removeprefix('docs/')})"


def catalog_markdown(rows):
    lines = ['## Catálogo integral gerado — símbolos nomeados BBB e Casa', '',
        'Gerado por `python3 tools/fase2_simbolos.py`; evidências e lacunas definidas acima.', '',
        'Uma linha por par jogo/símbolo. Rótulos que começam por `_` + dígito estão integralmente no TSV. ',
        '`M+` é offset no bloco alocado; `S=` é VA de armazenamento dos bytes, **não VA de execução**. ',
        '“sem C” significa ausência de entrada exata exportada; uma tradução do registrador prova o registro, não substitui o handler.', '']
    for game in ('bbb','cas'):
        lines += [f'### {game.upper()}', '',
            '| Símbolo | Origem/domínio | Corpo / endereço | Evidência | Lacuna |',
            '| --- | --- | --- | --- | --- |']
        for row in rows:
            if row['jogo'] != game or row['familia'] == 'rotulo_numerico':
                continue
            if row['definicao_M']:
                body = f"M+{row['definicao_M']}; S={row['destino_VA_armazenamento_ou_runtime']}; sem C"
            else:
                body = row['destino_VA_armazenamento_ou_runtime']
                body += '; ' + ('; '.join(md_link(p) for p in row['traducao'].split(';')) if row['traducao'] else 'sem C/tradução exata')
            lines.append(f"| `{row['simbolo']}` | {row['dominio']} | {body} | {row['evidencia']} | {row['lacuna'] or '—'} |")
        lines += ['']
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--originais', type=Path, default=REPO.parent)
    parser.add_argument('--check', action='store_true', help='compara saídas sem escrever')
    args = parser.parse_args()
    rows, registrations, summaries = analyze(REPO, args.originais)
    report = REPO / 'docs/FASE2-simbolos.md'
    require(report.exists(), 'falta o relatório narrativo docs/FASE2-simbolos.md')
    prefix = report.read_text().split(MARKER, 1)[0].rstrip()
    outputs = {
        'docs/fase2/simbolos.tsv': tsv(rows, list(rows[0])),
        'docs/fase2/runtime.tsv': tsv(registrations, list(registrations[0])),
        'docs/fase2/simbolos-resumo.json': json.dumps(summaries, indent=2, ensure_ascii=False) + '\n',
        'docs/FASE2-simbolos.md': prefix + '\n\n' + MARKER + '\n\n' + catalog_markdown(rows),
    }
    for relative, content in outputs.items():
        path = REPO / relative
        if args.check:
            require(path.read_text() == content, f'saída divergente: {relative}')
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
    print(json.dumps(summaries, indent=2, ensure_ascii=False))
    print('CHECK OK' if args.check else 'Catálogos gerados; nenhum binário/asset copiado.')


if __name__ == '__main__':
    main()
