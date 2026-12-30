#!/usr/bin/env python3
"""Enxame Beam concentrado: N agentes finos em paralelo via OpenCode Go
(beam-contributor, US$0). Cada agente: loop chat+tools (run/read/write),
brief autocontido, arquivo de saída disjunto. Sem Hermes.

Uso: beam-swarm.py tasks.json [--model beam-contributor] [--parallel 8]
tasks.json: [{"name": "...", "brief": "...", "outfile": "docs/...md"}]
"""
import argparse, asyncio, json, os, subprocess, sys, time, urllib.request, uuid

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

ROUTES = {"go": ("https://opencode.ai/inference/go", "custom.opencode-go", ["opencode.ai"]),
          "freeai": ("https://www.freeai.com/api", "custom.freeai", ["www.freeai.com"]),
          "nim": ("https://integrate.api.nvidia.com", "custom.nvidia-nim", ["integrate.api.nvidia.com"])}
ROUTE = "go"
ROOT = os.path.expanduser("~/workspace")
REPO = os.path.join(ROOT, "bbb-casa-3d")

TOOLS = [
    {"type": "function", "function": {
        "name": "run", "description": "Run a shell command (cwd ~/workspace). Returns stdout+stderr truncated.",
        "parameters": {"type": "object", "properties": {"cmd": {"type": "string"}}, "required": ["cmd"]}}},
    {"type": "function", "function": {
        "name": "write", "description": "Write a file inside ~/workspace/bbb-casa-3d (relative path).",
        "parameters": {"type": "object", "properties": {
            "path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}}},
]

def tool_run(cmd):
    try:
        p = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True, timeout=120)
        return (p.stdout + p.stderr)[:12000] or f"(exit {p.returncode}, no output)"
    except Exception as e:
        return f"ERROR {e}"

def tool_write(path, content):
    full = os.path.normpath(os.path.join(REPO, path))
    if not full.startswith(REPO):
        return "ERROR path fora do repo"
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w").write(content)
    return f"wrote {path} ({len(content)} bytes)"

def call_sync(model, messages):
    payload = {"model": model, "messages": messages, "tools": TOOLS, "max_tokens": 16384}
    base, conn, hosts = ROUTES[ROUTE]
    req = urllib.request.Request(base + "/v1/chat/completions",
        data=json.dumps(payload).encode(), method="POST")
    req.add_header("User-Agent", "opencode/1.0 (linux; x86_64)")
    req.add_header("Content-Type", "application/json")
    req.add_header("x-opencode-session", str(uuid.uuid4()))
    add_surrogate_to_request(req, conn, allowed_hosts=hosts)
    with urllib.request.urlopen(req, timeout=300) as r:
        return read_json_response(r)

SYSTEM = ("Você é um agente de análise de preservação de jogos. Trabalhe só no item "
          "pedido, use as ferramentas, grave o relatório final com write no arquivo "
          "indicado e responda com um resumo curto. Português. Sem inventar: "
          "só afirme o que verificou com comandos. Buscas sempre escopadas "
          "na pasta do projeto, nunca em / nem no disco inteiro.")

async def agent(task, model, sem):
    async with sem:
        t0 = time.time()
        msgs = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": task["brief"] + f"\n\nGrave o relatório em: {task['outfile']}"}]
        for step in range(30):
            try:
                res = await asyncio.to_thread(call_sync, model, msgs)
            except Exception as e:
                wait = min(60, 5 * (2 ** min(step, 4))) if '429' in str(e) else 5
                print(f"[{task['name']}] erro API passo {step}: {e} (backoff {wait}s)", flush=True)
                await asyncio.sleep(wait); continue
            msg = res["choices"][0]["message"]
            msgs.append(msg)
            calls = msg.get("tool_calls") or []
            if not calls:
                print(f"[{task['name']}] done {time.time()-t0:.0f}s steps={step+1}", flush=True)
                return task["name"], (msg.get("content") or "")[:500]
            for c in calls:
                fn = c["function"]["name"]
                args = json.loads(c["function"]["arguments"] or "{}")
                try:
                    if fn == "run":
                        out = await asyncio.to_thread(tool_run, args.get("cmd", ""))
                    elif fn == "write":
                        out = tool_write(args.get("path", ""), args.get("content", ""))
                    else:
                        out = "ERROR tool desconhecida"
                except Exception as e:
                    out = f"ERROR {e}. Tente de novo com argumentos válidos."
                msgs.append({"role": "tool", "tool_call_id": c["id"], "content": out})
        print(f"[{task['name']}] estourou passos", flush=True)
        return task["name"], "SEM CONCLUSÃO"

async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tasks"); ap.add_argument("--model", default="beam-contributor")
    ap.add_argument("--parallel", type=int, default=8)
    ap.add_argument("--route", default="go", choices=["go", "freeai", "nim"])
    a = ap.parse_args()
    global ROUTE; ROUTE = a.route
    tasks = json.load(open(a.tasks))
    sem = asyncio.Semaphore(a.parallel)
    print(f"swarm: {len(tasks)} agentes {a.model} paralelo={a.parallel}", flush=True)
    results = await asyncio.gather(*[agent(t, a.model, sem) for t in tasks])
    for name, summary in results:
        print(f"== {name}: {summary}")

if __name__ == "__main__":
    asyncio.run(main())
