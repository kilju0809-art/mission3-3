# mission3-2 적용 기록

[실제 PR #1](https://github.com/kilju0809-art/mission3-2/pull/1) · [적용 커밋 5ec807c](https://github.com/kilju0809-art/mission3-2/commit/5ec807c)

## Gemini API 실제 실행과 컨벤션 전후 비교

mission3-2 루트에서 커밋 전 실행했습니다. 첫 요청은 HTTP 400이었고 다음 실행은 요청 1회로 두 양식을 함께 생성했습니다. 모델은 gemini-3.5-flash-lite, temperature는 0.2, 출력 상한은 2048토큰입니다.

```bash
python ../mission3-3/main.py all --compare --reason "HTTP 오류 페이지를 성공으로 오판하는 문제 방지" --requirements "200 및 OK 본문 확인, 실제 AWS 재배포 없이 검토 가능한 테스트 제안"
```

```text
[INFO] Git status 수집 완료: 1개 파일
' M scripts/enable-http-verify.sh'
[INFO] Git diff 수집 완료: 38줄
[INFO] AI API 요청 중...
HTTP 헬스체크 검증 스크립트에서 응답 상태 코드 200과 본문 'OK'를 엄격하게 확인하도록 개선했습니다.
[INFO] AI API 요청 횟수: 1
```

| CLI 출력 발췌 | plain | team |
|---|---|---|
| 커밋 | HTTP 헬스체크 응답 검증 강화 | chore: fix(scripts): HTTP 헬스체크 응답 검증 강화 |
| PR | HTTP 헬스체크 응답 코드 및 본문 검증 강화 | fix: HTTP 헬스체크 응답 코드 및 본문 검증 강화 |

### 팀 양식으로 생성한 PR 본문 원문

```text
## Why
- HTTP 오류 페이지를 성공으로 오판하는 문제를 방지하기 위함입니다.
## What
- scripts/enable-http-verify.sh 파일에서 curl 연결 실패 시 종료 코드(28)를 확인하고, 성공 요청 시 HTTP 상태 코드 200과 본문이 'OK'인지 검증하는 로직을 추가했습니다.
## How to Test
- 1. 로컬 환경에서 웹 서버를 모킹하거나 테스트 대상을 구성합니다. 2. scripts/enable-http-verify.sh를 실행하여 HTTP 상태 코드 200과 본문 'OK'가 정상적으로 검증되는지 확인합니다. 3. 기대 결과: 200 상태 코드가 아니거나 본문이 'OK'가 아닐 경우 스크립트가 오류를 발생시키고 종료됩니다.
```

## AI 초안 → 최종 PR

1. 커밋에 붙은 중복 접두사를 fix 하나로 통일하고 도구에서도 스코프가 있는 접두사를 정규화하도록 수정했습니다.
2. Why에 curl이 HTTP 오류에도 정상 종료할 수 있다는 오판 원인을 추가했습니다.
3. What의 종료 코드 확인 설명을 28만 진행하고 나머지는 중단하는 조건으로 구체화했습니다.
4. 본문 OK 뒤의 줄바꿈까지 비교하므로 LF 한 개를 성공 조건에 명시했습니다.
5. 임시 파일이 남는지 검토할 수 있도록 종료 시 삭제 동작을 추가했습니다.
6. 모의 서버를 사용하라는 제안을 실제 AWS 호출 없이 확인할 수 있는 가짜 명령과 200·404·오류 코드 7 사례로 나눴습니다.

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
