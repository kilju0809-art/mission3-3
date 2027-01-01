# mission3-2 적용 기록

## 변경 대상과 검토 기준

`fix/verify-health-response` 브랜치에서 `scripts/enable-http-verify.sh`를 수정했습니다. 기존 curl은 HTTP 오류 페이지를 받아도 정상 종료할 수 있었습니다. 변경 후에는 HTTP 200과 저장소의 health 파일 내용(OK 뒤 LF 한 개)이 모두 일치해야 성공합니다. 규칙 추가 전에는 curl 종료 코드 28(시간 초과)인 경우만 다음 단계로 넘어갑니다. 시간 초과 하나로 장애 원인을 확정할 수는 없습니다.

## 안전 모드 비교

수정한 파일 한 개가 있는 mission3-2 루트에서 가상의 이메일을 변경 이유에 넣어 비교했습니다.

```bash
python ../mission3-3/main.py all --dry-run --safe-mode --reason demo@example.org
python ../mission3-3/main.py all --dry-run --no-safe-mode --reason demo@example.org
```

| 설정 | 실제 전송 미리보기의 reason | API 요청 |
|---|---|---|
| ON | `[MASKED]` | 0회 |
| OFF | `demo@example.org` | 0회 |

두 경우 모두 기본 10개 파일, diff 합계 200줄 제한을 적용합니다. 파일 수와 줄 수는 각각 `--max-files`, `--max-lines`로 변경할 수 있습니다. 실제 생성에는 안전 모드를 사용합니다.
