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
          "nim": ("https://integrate.api.nvidia.com", "custom.nvidia-nim", ["integrate.api.nvidia.com"]),
          "salgr": ("https://api.ai.salgr.top", "custom.salgr", ["api.ai.salgr.top"]),
          "c00l": ("https://claude.c00l.site", "custom.c00l", ["claude.c00l.site"])}
ROUTE = "go"
USE_TOOLS = True
RATE = None  # (lock, [timestamps])
async def rate_wait():
    if not RATE: return
    lock, ts = RATE
    while True:
        async with lock:
            now = time.time()
            ts[:] = [t for t in ts if now - t < 60]
            if len(ts) < 38:
                ts.append(now); return
            wait = 60 - (now - ts[0]) + 0.5
        await asyncio.sleep(wait)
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
    payload = {"model": model, "messages": messages, "max_tokens": 16384}
    if USE_TOOLS: payload["tools"] = TOOLS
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

async def agent_embed(task, model, sem):
    async with sem:
        t0 = time.time()
        code = open(os.path.expanduser(task["input"])).read()[:11000]
        msgs = [{"role": "system", "content": "Você traduz código decompilado. Responda SOMENTE com o relatório markdown final, sem preâmbulo, sem pedir ferramentas."},
                {"role": "user", "content": task["brief"] + "\n\n```c\n" + code + "\n```"}]
        for attempt in range(6):
            try:
                payload_msgs = msgs
                await rate_wait()
                res = await asyncio.to_thread(call_sync, task.get("model", model), payload_msgs)
                content = res["choices"][0]["message"].get("content") or ""
                if len(content) > 800:
                    tool_write(task["outfile"], content)
                    print(f"[{task['name']}] done {time.time()-t0:.0f}s tentativas={attempt+1} bytes={len(content)}", flush=True)
                    return task["name"], content[:200]
                print(f"[{task['name']}] resposta curta ({len(content)}B), retry", flush=True)
            except Exception as e:
                wait = min(60, 5 * (2 ** attempt)) if '429' in str(e) else 5
                print(f"[{task['name']}] erro {e} backoff {wait}s", flush=True)
                await asyncio.sleep(wait)
        return task["name"], "SEM CONCLUSÃO"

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
    ap.add_argument("--route", default="go", choices=["go", "freeai", "nim", "salgr", "c00l"])
    a = ap.parse_args()
    global ROUTE, USE_TOOLS, RATE; ROUTE = a.route
    if a.route == "c00l": RATE = (asyncio.Lock(), [])
    tasks0 = json.load(open(a.tasks))
    USE_TOOLS = not (tasks0 and "input" in tasks0[0])
    tasks = json.load(open(a.tasks))
    sem = asyncio.Semaphore(a.parallel)
    print(f"swarm: {len(tasks)} agentes {a.model} paralelo={a.parallel}", flush=True)
    fn = agent_embed if tasks and "input" in tasks[0] else agent
    results = await asyncio.gather(*[fn(t, a.model, sem) for t in tasks])
    for name, summary in results:
        print(f"== {name}: {summary}")

if __name__ == "__main__":
    asyncio.run(main())
