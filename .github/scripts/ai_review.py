import json, os, subprocess, sys, tempfile, time

diff = open(sys.argv[1], encoding="utf-8").read()[:20000]

prompt = """Review diff PR berikut sebagai QA engineer.
Beri temuan dalam dua kelompok: (1) potensi bug, (2) hambatan testability.
Untuk tiap temuan, sebut file dan fungsi, alasan,
severity (high/medium/low), dan saran perbaikan.
Terakhir, daftar test case yang belum ada.
Jangan komentari gaya penulisan. Jawab dalam bahasa Indonesia.

DIFF:
"""

base = os.environ["MODEL_BASE_URL"].rstrip("/")
key = os.environ["MODEL_API_KEY"]
models = [os.environ["MODEL_NAME"]] + [
    m.strip() for m in os.environ.get("MODEL_FALLBACKS", "").split(",") if m.strip()
]
log = []


def call(model, with_effort):
    payload = {"model": model, "messages": [{"role": "user", "content": prompt + diff}]}
    if with_effort:
        payload["reasoning_effort"] = "low"
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(payload, f)
    mulai = time.time()
    r = subprocess.run(
        [
            "curl", "-sS", "-X", "POST", base + "/chat/completions",
            "--max-time", "120",
            "-H", "Authorization: Bearer " + key,
            "-H", "Content-Type: application/json",
            "--data-binary", "@" + f.name,
            "-w", "\nHTTP_STATUS:%{http_code}",
        ],
        capture_output=True, text=True, timeout=180,
    )
    detik = round(time.time() - mulai, 1)
    body, _, status = r.stdout.rpartition("\nHTTP_STATUS:")
    return status.strip(), body, r.stderr, detik


for model in models:
    with_effort = True
    for attempt in range(3):
        status, body, err, detik = call(model, with_effort)
        if status == "200":
            try:
                data = json.loads(body)
                text = data["choices"][0]["message"]["content"]
                u = data.get("usage", {})
                info = (
                    "Model: " + model + ", waktu panggilan: " + str(detik) + " detik, token: masukan "
                    + str(u.get("prompt_tokens", "?")) + ", keluaran "
                    + str(u.get("completion_tokens", "?")) + ", total "
                    + str(u.get("total_tokens", "?"))
                )
                sys.stderr.write(info + "\n")
                print("## Review AI\n")
                print("_" + info + "_\n")
                print(text)
                sys.exit(0)
            except Exception:
                pass
        log.append("[" + model + "] status=" + status + " " + body[:400] + " " + err[:200])
        if status == "400" and with_effort:
            with_effort = False
            continue
        if status == "404":
            break
        time.sleep(5 * (attempt + 1))

sys.stderr.write("Semua model gagal:\n" + "\n".join(log) + "\n")
sys.exit(1)