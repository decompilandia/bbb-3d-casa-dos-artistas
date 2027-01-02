#!/usr/bin/env python3
"""Embed swarm: Nemotron (NIM) + Beam (freeai), max 8 simultaneous/provider.
Usage: nemotron-beam-swarm.py tasks.json repo_root
tasks: [{"name","outfile","input","brief","provider":"nemotron"|"beam"}]
Harness writes outfile; rejects short/empty; retries w/ backoff; a provider
with persistent 429/errors is stopped, the other continues.
"""
import asyncio, json, os, sys, time

sys.path.insert(0, os.path.expanduser("~/workspace/custom-connectors/custom.nvidia-nim/bin"))
sys.path.insert(0, os.path.expanduser("~/workspace/custom-connectors/custom.freeai/bin"))
sys.path.insert(0, os.path.expanduser("~/workspace/custom-connectors/custom.yuianai/bin"))
import nim, freeai, yuianai  # noqa: E402

MODELS = {"nemotron": "nvidia/nemotron-3-ultra-550b-a55b",
          "beam": "cheaperinference/beam-contributor", "qwen": "qwen4-35b-a3b"}
dead = {p: False for p in MODELS}
stats = {p: {"ok": 0, "fail": 0, "err": 0, "short": 0} for p in MODELS}
consec_err = {p: 0 for p in MODELS}

def call(provider, prompt):
    payload = {"model": MODELS[provider],
               "messages": [
                   {"role": "system", "content": "Você traduz código decompilado. Responda SOMENTE com o relatório markdown final em português, sem preâmbulo. Marque inferências como (inferência). Não invente offsets nem nomes."},
                   {"role": "user", "content": prompt}],
               "max_tokens": 12000, "temperature": 0.2}
    if provider == "nemotron":
        out = nim.call("/chat/completions", payload, timeout=600)
    elif provider == "qwen":
        out, _ = yuianai.call("/v1/chat/completions", payload, timeout=600)
    else:
        out = freeai.call("/chat/completions", payload)
    return out["choices"][0]["message"].get("content") or ""

async def run_task(task, repo, sems):
    provider = task["provider"]
    dest = os.path.join(repo, task["outfile"])
    if os.path.exists(dest) and os.path.getsize(dest) > 600:
        print(f"[{task['name']}] ja existe, pulando", flush=True)
        return True
    async with sems[provider]:
        if dead[provider]:
            stats[provider]["fail"] += 1
            print(f"[{task['name']}] skip: {provider} parado", flush=True)
            return False
        code = open(os.path.expanduser(task["input"])).read()
        prompt = task["brief"] + "\n\n```c\n" + code + "\n```"
        t0 = time.time()
        for attempt in range(4):
            try:
                content = await asyncio.to_thread(call, provider, prompt)
                if len(content) > 600:
                    dest = os.path.join(repo, task["outfile"])
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    open(dest, "w").write(content)
                    stats[provider]["ok"] += 1
                    consec_err[provider] = 0
                    print(f"[{task['name']}] {provider} ok {time.time()-t0:.0f}s bytes={len(content)} tent={attempt+1}", flush=True)
                    return True
                stats[provider]["short"] += 1
                print(f"[{task['name']}] {provider} curto {len(content)}B retry", flush=True)
            except Exception as e:
                stats[provider]["err"] += 1
                consec_err[provider] += 1
                print(f"[{task['name']}] {provider} erro tent={attempt+1}: {str(e)[:200]}", flush=True)
                if consec_err[provider] >= 6:
                    dead[provider] = True
                    print(f"!! {provider} parado: erros persistentes", flush=True)
                    break
                await asyncio.sleep(min(60, 10 * (2 ** attempt)))
        stats[provider]["fail"] += 1
        return False

async def main():
    tasks = json.load(open(sys.argv[1]))
    repo = os.path.expanduser(sys.argv[2])
    sems = {p: asyncio.Semaphore(8) for p in MODELS}
    t0 = time.time()
    results = await asyncio.gather(*(run_task(t, repo, sems) for t in tasks))
    print(f"RESULT wall={time.time()-t0:.0f}s ok={sum(results)}/{len(tasks)} stats={json.dumps(stats)} dead={dead}")

if __name__ == "__main__":
    asyncio.run(main())
