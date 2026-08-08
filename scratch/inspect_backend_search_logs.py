import subprocess

res = subprocess.run(["docker", "compose", "logs", "backend"], capture_output=True)
text = res.stdout.decode("utf-8", errors="ignore") + res.stderr.decode("utf-8", errors="ignore")

lines = text.splitlines()
matching = [l for l in lines if "POST /api/v1/search" in l or "500" in l or "Traceback" in l or "Exception" in l]

print(f"Total matching error/search log lines: {len(matching)}")
for line in matching[-50:]:
    print(line.encode("ascii", errors="replace").decode("ascii"))
