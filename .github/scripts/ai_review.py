import json, os, subprocess, sys, tempfile

diff = open(sys.argv[1], encoding="utf-8").read()[:20000]

prompt = """Review diff PR berikut sebagai QA engineer.
Beri temuan dalam dua kelompok: (1) potensi bug, (2) hambatan testability.
Untuk tiap temuan, sebut file dan fungsi, alasan,
severity (high/medium/low), dan saran perbaikan.
Terakhir, daftar test case yang belum ada.
Jangan komentari gaya penulisan. Jawab dalam bahasa Indonesia.

DIFF:
"""

payload = {
    "model": os.environ["MODEL_NAME"],
    "reasoning_effort": "low",
    "messages": [{"role": "user", "content": prompt + diff}],
}
with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
    json.dump(payload, f)

url = os.environ["MODEL_BASE_URL"].rstrip("/") + "/chat/completions"
result = subprocess.run(
    [
        "curl", "-sS", "-L", "-X", "POST", url,
        "--retry", "3", "--retry-all-errors", "--retry-delay", "5",
        "--max-time", "120",
        "-H", "Authorization: Bearer " + os.environ["MODEL_API_KEY"],
        "-H", "Content-Type: application/json",
        "--data-binary", "@" + f.name,
        "-w", "\nHTTP_STATUS:%{http_code}",
    ],
    capture_output=True, text=True, timeout=600,
)

body, _, status = result.stdout.rpartition("\nHTTP_STATUS:")
try:
    text = json.loads(body)["choices"][0]["message"]["content"]
except Exception:
    sys.stderr.write("HTTP status: " + status + "\n")
    sys.stderr.write("curl stderr: " + result.stderr + "\n")
    sys.stderr.write("Body: " + body[:2000] + "\n")
    sys.exit(1)

print("## Review AI\n")
print(text)