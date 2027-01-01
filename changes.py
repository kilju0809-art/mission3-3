"""Git 입력 수집 및 외부 전송 전 처리."""
from pathlib import Path
import re
import subprocess


def git(*args):
    result = subprocess.run(
        ["git", "--literal-pathspecs", *args], capture_output=True, timeout=30
    )
    if result.returncode:
        raise ValueError(f"git {args[0]} 실패. Git 저장소와 파일 접근 권한을 확인하세요.")
    return result.stdout.decode("utf-8", "replace")


def mask(text):
    text = re.sub(r"(?i)(?:api[_-]?key|password|token|secret|authorization)[\"']?\s*[:=].*",
                  "[SECRET]", text)
    return re.sub(r"[\w.+-]+@[\w.-]+|(?:AIza|AQ\.|sk-|ghp_|github_pat_|AKIA)[\w.-]{10,}",
                  "[MASKED]", text)


def collect(args):
    if not Path(".git").exists():
        raise ValueError("Git 프로젝트 루트에서 실행하세요.")
    status = git("status", "--porcelain=v1", "--no-renames", "-z", "-uall")
    records = [row for row in status.split("\0") if row]
    if not records:
        print("[INFO] 변경 사항이 없습니다. 파일을 수정하고 저장한 뒤 같은 명령을 다시 실행하세요.")
        return []
    print(f"[INFO] Git status 수집 완료: {len(records)}개 파일")
    changes = []
    remaining = args.max_lines
    for row in records:
        path = row[3:]
        if re.search(r"(?i)(^|/)(\.env.*|credentials.*|id_rsa|id_ed25519|.*\.(pem|key|p12))$", path):
            print("[제외] 민감 파일")
            continue
        print(mask(repr(row)))
        if len(changes) >= args.max_files or remaining <= 0:
            print("[주의] 전송 한도에 도달해 일부 변경 생략")
            break
        entry = {"status": row}
        if row[:2] == "??":
            entry["note"] = "미추적 파일은 이름만 제공됨"
        else:
            for label, flags in (("staged", ["--cached"]), ("unstaged", [])):
                patch = git("diff", "--no-ext-diff", "--no-textconv", "--no-color",
                            "--no-renames", *flags, "--", path)
                if "PRIVATE KEY-----" in patch:
                    raise ValueError("개인 키 감지. 변경 내역에서 제거하세요.")
                lines = patch.splitlines()
                if len(lines) > remaining:
                    print("[주의] diff 줄 제한으로 일부 생략")
                if lines and remaining:
                    entry[label] = "\n".join(lines[:remaining])
                    remaining -= min(remaining, len(lines))
        changes.append(entry)
    print(f"[INFO] Git diff 수집 완료: {args.max_lines - remaining}줄")
    if not changes:
        print("[INFO] 전송 가능한 변경 사항이 없습니다.")
    return changes
