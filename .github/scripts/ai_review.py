import json, os, sys, urllib.error, urllib.request

diff = open(sys.argv[1], encoding="utf-8").read()[:20000]

prompt = """Review diff PR berikut sebagai QA engineer.
Beri temuan dalam dua kelompok: (1) potensi bug, (2) hambatan testability.
Untuk tiap temuan, sebut file dan fungsi, alasan,
severity (high/medium/low), dan saran perbaikan.
Terakhir, daftar test case yang belum ada.
Jangan komentari gaya penulisan. Jawab dalam bahasa Indonesia.

DIFF:
"""

payload = json.dumps({
    "model": os.environ["MODEL_NAME"],
    "messages": [{"role": "user", "content": prompt + diff}],
}).encode()

req = urllib.request.Request(
    os.environ["MODEL_BASE_URL"].rstrip("/") + "/chat/completions",
    data=payload,
    headers={
        "Authorization": "Bearer " + os.environ["MODEL_API_KEY"],
        "Content-Type": "application/json",
    },
)

try:
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.load(r)
except urllib.error.HTTPError as e:
    sys.stderr.write(e.read().decode())
    sys.exit(1)

print("## Review AI\n")
print(data["choices"][0]["message"]["content"])