#!/usr/bin/env python3
"""Lê GLWF/100 do perfil BBB observado, sem executar jogos ou abrir assets.

Somente stdlib e leitura. --check valida todos os limites, campos, contadores,
strings, floats e referências ENTI->MESH. Tags/layouts novos são erros, nunca
blocos silenciosamente pulados. --json expõe registros e estatísticas no stdout.
As unidades e os significados ainda incertos estão documentados em
docs/FASE2-house-glw.md; os nomes dos campos não substituem essa evidência.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import struct
import sys


DEFAULT_APP = Path(__file__).resolve().parents[2] / "bbb-3d/installed/app"


class FormatError(ValueError):
    """Arquivo fora do perfil documentado, com localização do erro."""


class Reader:
    """Cursor limitado ao payload pai; offsets sempre físicos e finais exclusivos."""

    def __init__(self, data, start=0, end=None, label="file", chunks=None):
        self.data = data
        self.start = self.pos = start
        self.end = len(data) if end is None else end
        self.label = label
        self.chunks = [] if chunks is None else chunks

    def fail(self, message):
        raise FormatError(f"{self.label} @0x{self.pos:x}: {message}")

    def read(self, fmt):
        size = struct.calcsize("<" + fmt)
        if self.pos + size > self.end:
            self.fail(f"campo {fmt}: precisa de {size} bytes; restam {self.end - self.pos}")
        values = struct.unpack_from("<" + fmt, self.data, self.pos)
        if any(isinstance(v, float) and not math.isfinite(v) for v in values):
            self.fail("float não finito")
        self.pos += size
        return values[0] if len(values) == 1 else values

    def string(self):
        stop = self.data.find(b"\0", self.pos, self.end)
        if stop < 0:
            self.fail("string sem NUL dentro do payload")
        try:
            value = self.data[self.pos:stop].decode("ascii")
        except UnicodeDecodeError as exc:
            self.fail(f"string fora do perfil ASCII: {exc}")
        self.pos = stop + 1
        return value

    def count(self, value, minimum_size):
        if value > (self.end - self.pos) // minimum_size:
            self.fail(f"contador {value} não cabe no payload")
        return range(value)

    def chunk(self, expected):
        offset = self.pos
        tag, size = self.read("4sI")
        if tag != expected.encode("ascii"):
            self.fail(f"esperado {expected}, encontrado {tag!r} em 0x{offset:x}")
        stop = self.pos + size
        if stop > self.end:
            self.fail(f"{expected}: final 0x{stop:x} ultrapassa pai 0x{self.end:x}")
        meta = dict(tag=expected, offset=offset, payload=self.pos, size=size,
                    end=stop, parent=self.label)
        self.chunks.append(meta)
        child = Reader(self.data, self.pos, stop, f"{expected}@0x{offset:x}", self.chunks)
        self.pos = stop
        return meta, child

    def done(self):
        if self.pos != self.end:
            self.fail(f"{self.end - self.pos} bytes não interpretados")


def frame(reader, tag):
    meta, r = reader.chunk(tag)
    time, x, y, z, pitch, yaw, roll, sx, sy, sz = r.read("10f")
    r.done()
    return dict(chunk=meta, time=time, position=[x, y, z],
                rotation=[pitch, yaw, roll], scale=[sx, sy, sz])


def environment(reader):
    _, r = reader.chunk("ENVI")
    _, c = r.chunk("AMBL")
    ambient = c.read("3f")
    c.done()
    _, c = r.chunk("SKYB")
    sky = dict(enabled=c.read("B"), path=c.string(), scale=c.read("f"),
               y_offset=c.read("f"))
    c.done()
    _, c = r.chunk("CAME")
    camera = dict(clear_rgb=c.read("3f"), near=c.read("f"), far=c.read("f"))
    c.done()
    _, c = r.chunk("FOGP")
    fog = dict(mode=c.read("B"), rgb=c.read("3f"), near=c.read("f"), far=c.read("f"))
    c.done()
    r.done()
    return dict(ambient_rgb=ambient, sky=sky, camera=camera, fog=fog)


def mesh(reader):
    meta, r = reader.chunk("MESH")
    name, resource = r.string(), r.string()
    tail = r.pos
    kind, count = r.read("2B")
    layers = []
    for index in r.count(count, 17):
        offset = r.pos
        path = r.string()
        flags, blend, u, v = r.read("iiff")
        layers.append(dict(index=index, offset=offset, path=path, flags=flags,
                           blend=blend, scale=[u, v]))
    r.done()
    return dict(chunk=meta, name=name, resource=resource, tail_offset=tail,
                tail_size=r.end - tail, kind=kind, layer_count=count, layers=layers)


def entity(reader):
    meta, r = reader.chunk("ENTI")
    name, resource = r.string(), r.string()
    tail = r.pos
    shininess, alpha, red, green, blue, blend, fx, visible, count = r.read("5fBiBB")
    options = [r.string() for _ in r.count(count, 1)]
    base = frame(r, "EFRM")
    ameta, anim = r.chunk("EANM")
    limit = anim.read("f")
    keys = []
    while anim.pos < anim.end:
        keys.append(frame(anim, "EKFR"))
    anim.done()
    _, props = r.chunk("EFDS")
    fields = []
    while props.pos < props.end:
        fmeta, fld = props.chunk("EFLD")
        fields.append(dict(chunk=fmeta, key=fld.string(), value=fld.string()))
        fld.done()
    props.done()
    r.done()
    return dict(chunk=meta, name=name, resource=resource, tail_offset=tail,
                tail_size=r.end - tail, shininess=shininess, alpha=alpha,
                rgb=[red, green, blue], blend=blend, fx=fx, visible=visible,
                option_count=count, options=options, frame=base,
                animation=dict(chunk=ameta, limit=limit, keys=keys), fields=fields)


def histogram(values):
    """Lista de pares, preservando tipos dos valores no JSON."""
    return [[value, count] for value, count in
            sorted(Counter(values).items(), key=lambda pair: pair[0])]


def numeric_stats(values):
    values = list(values)
    return dict(count=len(values), min=min(values) if values else None,
                max=max(values) if values else None, distinct=len(set(values)),
                zero=values.count(0), one=values.count(1),
                negative_zero=sum(v == 0 and math.copysign(1, v) < 0 for v in values))


def frame_stats(frames):
    frames = list(frames)
    result = {"time": numeric_stats(f["time"] for f in frames)}
    for field in ("position", "rotation", "scale"):
        result[field] = [numeric_stats(f[field][i] for f in frames) for i in range(3)]
    return result


def statistics(world):
    meshes, entities = world["meshes"], world["entities"]
    layers = [layer for m in meshes for layer in m["layers"]]
    keys = [key for e in entities for key in e["animation"]["keys"]]
    fields = [f for e in entities for f in e["fields"]]
    result = dict(chunks=dict(sorted(Counter(c["tag"] for c in world["chunks"]).items())),
                  mesh_kinds=histogram(m["kind"] for m in meshes),
                  mesh_tail_sizes=histogram(m["tail_size"] for m in meshes),
                  mesh_layer_counts=histogram(m["layer_count"] for m in meshes),
                  mesh_resource_names=len({m["resource"] for m in meshes}),
                  texture_nonempty=sum(bool(l["path"]) for l in layers),
                  entity_tail_sizes=histogram(e["tail_size"] for e in entities),
                  entity_prefix={}, entity_options=[], layers=[],
                  animation_limits=histogram(e["animation"]["limit"] for e in entities),
                  key_counts=histogram(len(e["animation"]["keys"]) for e in entities),
                  field_counts=histogram(len(e["fields"]) for e in entities),
                  field_keys=histogram(f["key"] for f in fields),
                  classes=histogram(f["value"] for f in fields if f["key"] == "class"),
                  base_frames=frame_stats(e["frame"] for e in entities),
                  key_frames=frame_stats(keys))
    for field in ("shininess", "alpha", "blend", "fx", "visible", "option_count"):
        result["entity_prefix"][field] = histogram(e[field] for e in entities)
    result["entity_prefix"]["rgb"] = [histogram(e["rgb"][i] for e in entities)
                                       for i in range(3)]
    for i in range(max((e["option_count"] for e in entities), default=0)):
        result["entity_options"].append(histogram(e["options"][i] for e in entities
                                                  if len(e["options"]) > i))
    for i in range(max((m["layer_count"] for m in meshes), default=0)):
        rows = [m["layers"][i] for m in meshes if len(m["layers"]) > i]
        result["layers"].append(dict(index=i, paths=histogram(l["path"] for l in rows),
                                      parameters=histogram((l["flags"], l["blend"],
                                                            *l["scale"]) for l in rows)))
    return result


def parse(data):
    """Valida o arquivo inteiro; não abre nenhuma referência textual encontrada."""
    outer = Reader(data)
    _, r = outer.chunk("GLWF")
    outer.done()
    version = r.read("I")
    if version != 100:
        r.fail(f"perfil não suportado: palavra inicial {version}, esperado 100")
    env = environment(r)
    _, ms = r.chunk("MSHS")
    meshes = []
    while ms.pos < ms.end:
        meshes.append(mesh(ms))
    ms.done()
    _, es = r.chunk("ENTS")
    entities = []
    while es.pos < es.end:
        entities.append(entity(es))
    es.done()
    r.done()
    for label, rows in (("MESH", meshes), ("ENTI", entities)):
        names = [row["name"] for row in rows]
        if len(set(names)) != len(names):
            raise FormatError(f"nomes {label} duplicados")
    names = {m["name"] for m in meshes}
    missing = sorted({e["resource"] for e in entities} - names)
    if missing:
        raise FormatError(f"ENTI sem MESH correspondente: {missing}")
    world = dict(size=len(data), sha256=hashlib.sha256(data).hexdigest(),
                 version_word=version, environment=env, meshes=meshes,
                 entities=entities, chunks=outer.chunks, unparsed_bytes=0)
    world["statistics"] = statistics(world)
    return world


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def summary(path, world):
    s = world["statistics"]
    env = world["environment"]
    print(f"FILE {path}")
    print(f"bytes={world['size']} sha256={world['sha256']} GLWF_word={world['version_word']}")
    print("ENVI " + compact(env))
    print(f"MESH={len(world['meshes'])} nomes_recurso_distintos={s['mesh_resource_names']} "
          f"tipos={compact(s['mesh_kinds'])}")
    print(f"MESH caudas_bytes={compact(s['mesh_tail_sizes'])} "
          f"contadores_camadas={compact(s['mesh_layer_counts'])} "
          f"texturas_nao_vazias={s['texture_nonempty']}")
    print(f"ENTI={len(world['entities'])} referencias_MESH_ausentes=0 "
          f"caudas_bytes_min_max={min((e['tail_size'] for e in world['entities']), default=0)},"
          f"{max((e['tail_size'] for e in world['entities']), default=0)}")
    print("CHUNKS " + compact(s["chunks"]))
    print(f"EANM limites={compact(s['animation_limits'])} "
          f"keyframes_por_entidade={compact(s['key_counts'])}")
    print(f"EFDS campos_por_entidade={compact(s['field_counts'])} "
          f"chaves_distintas={len(s['field_keys'])}")
    print(f"HIERARQUIA ENTI_irmaos={len(world['entities'])} ENTI_aninhados=0 "
          "campo_pai=nao_identificado")
    print(f"GLW CHECK OK: chunks={len(world['chunks'])} sobras=0 "
          "limites/contadores/strings/floats_finitos/referencias=OK")


def discover(inputs):
    result = []
    for path in inputs:
        path = path.expanduser().resolve()
        if path.is_dir():
            found = sorted(p for p in path.rglob("*")
                           if p.is_file() and p.suffix.lower() == ".glw")
            if not found:
                raise FormatError(f"nenhum .glw em {path}")
            result.extend(found)
        elif path.is_file():
            result.append(path)
        else:
            raise FormatError(f"entrada não encontrada: {path}")
    return sorted(set(result))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="*", type=Path,
                    help="arquivos .glw ou diretórios (busca recursiva; padrão: instalação BBB externa)")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="validação completa e resumo (padrão)")
    mode.add_argument("--json", action="store_true", help="mesma validação; todos os registros/offsets/estatísticas")
    args = ap.parse_args(argv)
    try:
        paths = discover(args.paths or [DEFAULT_APP])
        results = []
        for path in paths:
            try:
                world = parse(path.read_bytes())
            except (FormatError, OSError) as exc:
                raise FormatError(f"{path}: {exc}") from exc
            if args.json:
                results.append(dict(path=str(path), **world))
            else:
                summary(path, world)
        if args.json:
            print(json.dumps(results, ensure_ascii=False, indent=2, allow_nan=False))
        else:
            print(f"FILES CHECKED={len(paths)}; somente parser/check; nenhum jogo; nenhum render")
    except (FormatError, OSError) as exc:
        print(f"GLW CHECK FAILED: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
