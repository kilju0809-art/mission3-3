# mission3-3 · Git 변경 설명 도우미

[실제 적용 PR #1](https://github.com/kilju0809-art/mission3-2/pull/1) · [Gemini 생성 결과, 최종 수정 6건과 안전 모드 비교](BONUS.md)

Python 3.10 이상과 Git으로 실행하는 한국어 CLI입니다. 프로젝트 루트에서 `python main.py all`을 실행하면 변경 요약, 커밋 제목, PR 제목과 본문을 Gemini REST API 요청 한 번으로 작성합니다. 검토한 문구를 복사해 사용하세요. 도구는 커밋, push, PR 등록을 수행하지 않습니다.

## 설치와 첫 실행

표준 라이브러리만 사용하므로 pip 설치가 필요 없습니다. PowerShell에서 다음을 실행합니다.

```powershell
git clone https://github.com/kilju0809-art/mission3-3.git
cd mission3-3
python --version
git --version
python main.py --help
```

복제 직후에는 변경 사항이 없습니다. README.md에 설명 한 줄을 직접 수정하고 저장한 뒤 먼저 전송 내용을 확인하세요.

```powershell
python main.py all --dry-run
```

[Google AI Studio](https://aistudio.google.com/apikey)에서 발급받은 Gemini 키를 현재 터미널 환경변수에만 넣습니다. 아래 입력창은 키를 화면에 표시하지 않습니다.

```powershell
$env:AI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'Gemini API Key' -AsSecureString)).Password
python main.py all --reason "처음 실행하는 사용자의 혼란 방지" --requirements "설치 절차를 짧게 설명"
Remove-Item Env:AI_API_KEY
```

Bash에서는 아래처럼 설정합니다.

```bash
read -rsp 'Gemini API Key > ' AI_API_KEY
export AI_API_KEY
python main.py all
unset AI_API_KEY
```

## 필요한 결과만 만들기

키가 설정된 상태에서 필요한 명령 하나만 선택하세요. 다른 저장소에서는 해당 루트로 이동하고 main.py의 경로만 바꿉니다.

```bash
python main.py commit --convention team
python main.py all --compare
python main.py pr --reason "설치 단계 누락 방지" --temperature 0.2 --max-tokens 2048
python main.py all -model gemini-3.5-flash-lite -safe-mode
python ../mission3-3/main.py all --max-files 3 --max-lines 100
```

| 옵션 | 기본값 | 선택 기준 |
|---|---|---|
| --model | gemini-3.5-flash-lite | 사용 계정에서 지원하는 텍스트 모델 ID로 교체 가능 |
| --temperature | 0.2 | 0~2 범위. 낮으면 표현이 일관되고 높으면 다양해집니다. |
| --max-tokens | 2048 | 출력 토큰 상한. 너무 작으면 JSON이 잘리고 너무 크면 긴 출력에 비용이 늘 수 있습니다. |
| --reason / --requirements | 빈 문자열 | 변경 배경과 검토 기준을 제공해 추측을 줄입니다. |
| --convention | plain | team은 제목 접두사를 적용합니다. |
| --compare | 꺼짐 | 같은 입력으로 team과 plain 두 초안을 한 요청에 생성합니다. 출력 토큰 한도는 두 초안이 공유합니다. |
| --dry-run | 꺼짐 | 최종 프롬프트만 로컬 출력하며 키 없이도 사용합니다. |

## 출력 예시

아래는 README 변경을 가정한 형식 예시입니다. commit은 커밋 제목 한 줄, pr은 PR 제목과 본문, all은 두 결과를 함께 표시합니다.

```text
--- 변경 요약 ---
README에 설치 후 첫 실행 안내를 추가했습니다.

--- Commit Message ---
docs: 첫 실행 전 변경 파일 준비 방법 안내

--- PR Title ---
docs: 변경 사항이 없을 때의 첫 실행 절차 안내
--- PR Body ---
## Why
- 복제 직후 결과가 생성되지 않는 이유를 알려야 합니다.
## What
- README에 파일을 수정하고 전송 내용을 미리 보는 순서를 추가했습니다.
## How to Test
- README 한 줄을 수정하고 python main.py all --dry-run으로 diff와 요청 횟수 0을 확인합니다.
[INFO] AI API 요청 횟수: 1
```

## 입력부터 검증까지

```text
Git status + staged/unstaged diff → collect() → 파일 제외·분량 제한
                                           ↓
변경 이유 + 요구사항 → prompt() → 마스킹·명령별 JSON 필드 지정
                                ├─ --dry-run → 입력 확인 후 종료 (0회)
                                └─ generate() → Gemini HTTPS POST (1회)
                                                 ↓
                              render() → 필드 검증·제목 정리·PR 출력
```

수집과 API 호출을 분리해 전송 전에 입력을 확인할 수 있습니다. 프롬프트와 출력 처리도 분리해 모델이 바뀌어도 같은 제목 길이와 섹션 규칙을 적용합니다.

1. [changes.py](changes.py)가 git status --porcelain=v1 -z로 파일 목록을 읽고 git diff --cached와 git diff를 분리합니다. 같은 파일의 스테이징 전후 변경이 모두 포함됩니다. 미추적 파일은 이름만 포함되므로 내용까지 필요하면 먼저 해당 파일을 git add 하세요.
2. [main.py](main.py)는 변경 이유, 요구사항, Git 자료를 구분하고 diff 내부의 지시를 무시하도록 요청합니다. Gemini generateContent에 HTTPS POST로 JSON을 보내며 키는 x-goog-api-key 헤더에만 넣습니다. AI_API_KEY를 우선하고 없으면 GEMINI_API_KEY를 읽습니다.
3. candidates의 본문에서 JSON을 파싱합니다. 빈 필드나 잘린 JSON은 오류로 처리합니다. 제목 줄바꿈을 없애고 커밋은 50자 이내를 권장하며 최대 72자, PR은 최대 80자로 줄입니다. Why, What, How to Test는 코드에서 헤더와 불릿을 붙입니다. 생략된 맥락과 테스트 방법은 사람이 최종 검토합니다.

## 재생성과 후처리 비교 및 선택 이유

**형식 오류는 로컬 후처리로 교정합니다.** 제목 길이와 불릿처럼 정답이 정해진 규칙은 Python으로 즉시 검사할 수 있습니다. 이미 확인한 변경 설명을 유지하면서 실행당 API 요청을 1회로 제한하는 것이 선택 기준입니다.

| 판단 기준 | AI 재생성 | 로컬 후처리 |
|---|---|---|
| 비용과 응답 시간 | 다시 호출하면 토큰 사용량과 네트워크 대기가 늘어남 | 추가 요청 0회 |
| 일관성 | 문장이 달라지거나 같은 형식 오류가 반복될 수 있음 | 같은 응답에는 같은 길이·헤더 규칙 적용 |
| 의미 보존 | 긴 문장을 자연스럽게 다시 요약할 수 있지만 사실관계가 달라질 수 있음 | 기존 표현을 유지하지만 잘린 끝부분에 중요한 조건이 있을 수 있음 |

예를 들어 75자 커밋 제목은 경고 후 앞 71자 이내에 말줄임표를 붙입니다. 51~72자는 권장 길이만 넘어 원문을 유지합니다. PR 제목은 최대 80자입니다. 본문은 why, what, test의 값을 검사한 뒤 Why, What, How to Test 아래에 각각 불릿으로 배치합니다.

내용이 비었거나 JSON이 잘리면 추측해서 채우지 않고 오류로 종료합니다. 배경이 부정확하면 변경 이유를 보충하고, 출력이 잘렸다면 토큰 상한을 조정해 사용자가 다시 실행합니다.

### 적용 전 검토

- 제목 끝에 생략된 부정어나 예외 조건이 있는지 diff와 대조합니다.
- What의 파일명과 동작이 실제 변경과 맞는지, How to Test가 미실행 검증을 성공으로 표현하지 않았는지 확인합니다.
- 복사할 문구에 연락처, 키, 내부 주소가 포함되지 않았는지 확인합니다.

## 우선 개선 기능과 적용 순서

**가장 먼저 전송할 파일과 변경 구간을 선택하는 기능을 도입합니다.** 현재는 변경량이 한도를 넘으면 앞부분만 전달되고, 스테이징한 내용과 작업 중인 내용이 함께 들어갑니다. 잘못된 범위를 전송하면 민감정보가 노출되거나 초안이 실제 커밋과 달라질 수 있어 입력 범위를 먼저 개선합니다.

아래는 향후 계획입니다. 정보 노출 위험, 결과 정확도, 반복 작업 절감 순으로 우선순위를 정했습니다.

| 순위 | 도입 기능과 이유 | 완료 기준 |
|---|---|---|
| 1 | 스테이징된 변경만 선택하는 `--staged-only`와 파일별 제외 옵션. 불필요한 코드 전송을 예방합니다. | 같은 파일에 두 종류의 변경이 있어도 미리보기에는 선택한 변경만 남고 빈 선택은 0회 요청으로 종료 |
| 2 | 생략한 파일 목록과 요약 근거 표시. 1단계에서 선택한 범위 안에서 누락을 확인할 수 있게 합니다. | 한도를 넘긴 파일과 요약에 사용한 파일을 구분해 표시 |
| 3 | 저장소별 컨벤션 설정 파일. 입력과 검토 기준이 안정된 뒤 반복 옵션 입력을 줄입니다. | 설정이 없으면 기존 기본값을 유지하고 명시한 CLI 옵션이 설정 파일보다 우선 |

## 안전 모드와 비용

기본 --safe-mode는 이메일, 키 패턴, 비밀번호·토큰 할당을 가립니다. --no-safe-mode는 패턴 마스킹을 끕니다. 두 모드 모두 .env 계열, PEM, KEY 등은 제외하고 개인 키 표식 발견 시 중단합니다. 기본 최대 10개 파일과 diff 합계 200줄을 --max-files, --max-lines로 조절합니다. 전체 프롬프트 50,000자 초과 시 전송을 차단합니다.

가상 입력 `contact = demo@example.org`는 ON에서 `contact = [MASKED]`, OFF에서 원문으로 남습니다. 비교할 때는 가상 데이터와 --dry-run만 사용하세요. 정규식이 모든 개인정보를 찾을 수는 없습니다. 외부 전송이 허용된 코드만 사용하세요.

변경 없음, 키 누락, 미리보기는 요청 0회입니다. 실제 생성은 최대 1회이며 자동 재시도하지 않습니다. 모델별 요금과 할당량을 확인하세요.

## 팀 컨벤션

[실제 생성 결과 비교](BONUS.md)에서 팀형 커밋에 `chore: fix(scripts):`가 중복됐습니다. 최종 커밋은 `fix: HTTP 헬스체크 응답 검증 강화`로 정리했습니다. 이후 render()가 `fix(scripts):`를 `fix:`로 정규화한 뒤 기본 접두사가 필요한지 판단하도록 수정했습니다.

이전 mission3-2의 커밋은 Record, Fix, Document처럼 동작을 앞에 둔 짧은 제목이 중심입니다. 이번 팀 규칙은 변경 유형을 먼저 명시하고 한국어로 동작과 대상을 적습니다. team은 feat/fix/docs/refactor/chore 중 하나를 요구하며 누락 시 chore로 보정합니다. PR은 배경, 변경, 검증 순서로 작성합니다.

동일한 문서 변경의 형식 비교 예시는 plain의 “배포 절차 설명 추가”와 team의 “docs: 배포 절차 설명 추가”입니다.

## 오류 대응

변경이 없으면 요청 0회로 정상 종료(0)합니다. 전송할 변경이 있지만 키가 없으면 요청 0회로 오류 종료(1)합니다. 같은 터미널에서 키를 설정한 뒤 기존 명령을 다시 실행하세요.

- 변경 사항이 없습니다 → 루트에서 파일을 저장한 후 다시 실행합니다.
- AI_API_KEY 환경변수가 설정되지 않았습니다 → 실행할 터미널에서 키를 설정합니다.
- HTTP 400/401/403 → 키와 모델 사용 권한, 옵션을 확인합니다. 404는 모델 ID, 429는 할당량을 확인합니다.
- 연결 실패 → Git 설치와 네트워크 연결, 40초 요청 시간 제한을 확인합니다. 응답이 잘렸다면 출력 토큰 상한을 조정합니다.
- 정상 종료는 0, 처리 오류는 1, CLI 인자 오류는 2입니다.
