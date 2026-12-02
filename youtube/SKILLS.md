# 저장된 스킬 정리 (2026-12-02 기준)

이 저장소 `.claude/skills/`에 있는 스킬 6개. 모두 인스타 캐러셀 「월 1000만원 버는 유튜브 채널 만드는 법 — 클로드로 굴리는 유튜브 자동화」의 단계를 옮긴 것이다.
호출은 슬래시(`/yt-research`)로 하거나, 설명란의 자연어("리서치 돌려줘")로 하면 자동으로 걸린다.

## 한눈에

| 순서 | 스킬 | 캐러셀 단계 | 한 줄 역할 | 사용자가 멈추는 곳 |
|---|---|---|---|---|
| 0 | **yt-autopilot** | 8컷 "알아서 굴러가요" | 아래 5개를 하루 1편 루틴으로 순서대로 부르고 `youtube/STATE.md`에 기록 | 게이트 1(대본), 게이트 2(초안) |
| 1 | **yt-research** | 1단계 리서치 에이전트 | 이번 달 터진 얼굴 없는 영상 찾기 + 자막 확보 → 리서치 카드 | — |
| 2 | **yt-script** | 2단계 대본 업그레이드 | 벤치 구조만 빌린 8분 한국어 오리지널 대본 + 제목·썸네일 + 장면 JSON | 게이트 1 |
| 3 | **yt-produce** | 3·4단계 Higgsfield 연결 + 무촬영 제작 | 스틸 + 핵심 장면 애니메이션 + 한국어 내레이션 + 자막 → 1920×1080 MP4 | 견적 승인, 게이트 2 |
| 4 | **yt-shorts-multiply** | 5단계 숏폼으로 불리기 | 롱폼에서 쇼츠 3개(9:16) 자르고 자막·엔드카드 | — |
| 5 | **yt-publish** | 결과(발행 일정) | 예약 업로드 + 설명란·챕터·AI 표시 + 매일 지표 기록 | 업로드 전 "올려" 한마디 |

## 스킬별 상세

### yt-autopilot — 지휘자
- **부르는 말**: `/yt-autopilot`, "오늘 유튜브 돌려줘", "다음 편 진행해", "채널 상태 알려줘"
- **하는 일**: `youtube/STATE.md`의 첫 미완료 항목부터 이어감 → 잔액 확인(Higgsfield·vidIQ·ElevenLabs) → 어제 지표 기록 → research→script→produce→shorts→publish 순서 실행 → 하루 끝 보고.
- **규칙**: 크레딧·업로드는 게이트 승인 없이 쓰지 않음. 하루 롱폼 1 + 쇼츠 3 상한. 주 1회 리서치 갱신, 평균 3배 터진 편은 48시간 내 후속편.
- **파일**: `.claude/skills/yt-autopilot/SKILL.md`

### yt-research — 리서치 에이전트
- **부르는 말**: `/yt-research [키워드]`, "이번 달 터진 영상 찾아줘", "이번 주 주제 뽑아줘"
- **하는 일**: Apify `delicious_zebu/youtube-video-scraper-by-keyword`(검색·조회수·구독자·날짜) → `scripts/rank_outliers.py`로 **배수(조회수÷구독자)** 정렬 → Apify `johnvc/YoutubeTranscripts`(언어 ko/en)로 자막 확보 → `youtube/research/YYYY-MM-DD-runN.md` 카드(A 1순위 후보 / B 참고 / C 버린 것 / D 이번 주 주제 3개 / E 자막 현황). vidIQ 크레딧이 10 이상이면 `vidiq_outliers`·`vidiq_video_transcript`를 대신 씀.
- **비용**: 1회 약 $0.1~0.2(Apify). 상한 $0.5 또는 vidIQ 40크레딧.
- **이미 돌린 것**: `youtube/research/2026-11-28-run1.md` (68편, 자막 4건).
- **파일**: `.claude/skills/yt-research/SKILL.md`, `.claude/skills/yt-research/scripts/rank_outliers.py`

### yt-script — 대본 업그레이드
- **부르는 말**: `/yt-script [주제 또는 후보 번호]`, "대본 써줘", "훅 더 세게"
- **하는 일**: 벤치 자막을 뼈대만 해체(`01-benchmark-structure.md`) → 수치를 1차 출처로 교체 + 한국 각도 3개 + **사용자 1차 경험 한 단락**(`02-sources.md`) → 8분 대본(`03-script.md`, 훅→약속→문제→전개 4~5블록→경험→결론→CTA) → 훅 채점·제목 3안·썸네일 문구·설명란·챕터(`04-package.md`) → 장면 45~60개 JSON(`05-scenes.json`, yt-produce 입력).
- **규칙**: 벤치 문장 5어절 이상 연속 일치 금지. 출처 없는 수치 금지. 수익 보장·투자 권유 금지. 끝은 항상 "이대로 제작 들어갈까요, 고칠까요?"
- **같이 쓰는 계정 스킬**: `youtube-agent`(훅 공식 21개, 훅 5속성 채점표, 제목·썸네일 검사표, 말투 프로필)
- **파일**: `.claude/skills/yt-script/SKILL.md`

### yt-produce — 카메라 없이 제작
- **부르는 말**: `/yt-produce <slug>`, "영상 만들어줘", "초안 보여줘"
- **세 경로**:
  - A. Higgsfield 번들 `faceless-video` 워크플로(완전 애니메이션). 10초 블록당 20크레딧이라 8분 ≈ 960크레딧. 2분 이하 또는 충전 후에만.
  - **B. 하이브리드(기본)**: 스타일 키 1장 + 장면 스틸 50장(`seedream_5_5`, 1크레딧/장) + 핵심 4장면 애니메이션(`minimax_h3` 2K 10초, 20크레딧/장면) + ElevenLabs 커넥터 한국어 내레이션(장면당 1파일) + 로컬 조립. 편당 약 135 Higgsfield 크레딧.
  - C. 무크레딧 폴백: `code-2d-video` 계정 스킬 또는 스틸 라이브러리 재사용.
- **조립기**: `scripts/assemble.py <episode_dir> [--music …]` — 장면 길이=내레이션 길이+0.45초, 스틸은 Ken Burns, 클립은 트림·반복, 한글 자막(Pretendard ExtraBold)과 상단 큰 숫자 굽기, BGM 덕킹, loudnorm −16 LUFS → `final_16x9.mp4`, `timeline.json`, `captions.ass`, `poster.jpg`. 합성 데이터로 테스트 완료.
- **한국어 내레이터 후보(ElevenLabs voice_id)**: 남성 차분 Eden `UWZvT70fpBxNM9yRs92q`, Han `AdcQV41LYGWog0GhBtnU`, Min-joon `nbrxrAz3eYm9NgojrmFK` / 남성 밝음 Pogo `fRVnc0aOA0UgewWZM2tZ` / 여성 Jiyu `6sE3IP813x7PbtD2KFRF`, Jennie `z6Kj0hecH20CdetSElRT`. 한 번 정하면 `voice.lock`에 고정.
- **승인 지점**: 견적표 → 스틸 3장 결 확인 → 스틸 시트 전체 → (그 다음에야) 애니메이션 4장면.
- **파일**: `.claude/skills/yt-produce/SKILL.md`, `.claude/skills/yt-produce/scripts/assemble.py`

### yt-shorts-multiply — 숏폼 3개
- **부르는 말**: `/yt-shorts-multiply <slug>`, "쇼츠로 잘라줘", "릴스 버전"
- **하는 일**: A 훅 클립(0:00~, 30~40초) / B 반전 클립(약 4:30, 40~55초) / C 숫자 클립(30~45초)을 `timeline.json`·`05-scenes.json`으로 고르고, 기존 `shorts/pipeline/render.py`로 세로 변환(센터 크롭 또는 상하 밴드) + 자막 + "전체 영상은 채널에 ▶" 엔드카드. `shorts/meta.json`에 제목·해시태그·고정 댓글.
- **규칙**: 결론은 넣지 않음(롱폼으로 보내야 함). 자막은 원문 사용(음성 인식 금지). 편당 3개 상한.
- **파일**: `.claude/skills/yt-shorts-multiply/SKILL.md`

### yt-publish — 예약 발행 + 지표
- **부르는 말**: `/yt-publish <slug>`, "올려줘", "내일 9시로 잡아줘", "어제 지표 기록해줘"
- **하는 일**: `publish.json` 확정(제목 30자, 설명란 첫 2줄, 챕터, 출처, AI 제작 고지, 태그 10개) → `shorts/pipeline/upload.py`로 롱폼(다음날 09:00 KST) 예약 → 받은 video id를 쇼츠 설명란 첫 줄에 넣어 쇼츠 3개(12:00 / 18:00 / 다음날 08:00) 예약 → `stats.py`로 매일 지표를 `STATE.md`에 기록.
- **전제**: 환경 비밀 `YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN` (발급 절차 `shorts/04-youtube-setup.md`). 아직 등록 안 됨.
- **파일**: `.claude/skills/yt-publish/SKILL.md`

## 스킬 밖에 저장한 것

| 경로 | 내용 |
|---|---|
| `youtube/00-operating-plan.md` | 니치(AI·테크 한국어 설명), 수익 계산(RPM 15,000원 → 월 1000만원에 67만 뷰), 하루 루틴, 지표 규칙, 잔액, 정책 7개 |
| `youtube/STATE.md` | 지금 단계 체크리스트, 잔액, 지표 표, 에피소드 목록 |
| `youtube/README.md` | 폴더 안내 |
| `youtube/research/2026-11-28-run1.md` + `transcripts/` | 리서치 1회차 카드와 벤치 자막 4건(구조 분석 전용) |
| `benchmarks/2026-10-19-ai-tutorial-carousel.md` | 이 캐러셀 자체의 8축 DNA 해체(인스타 캐러셀 제작용, 앱 `warm` 테마의 근거) |

## 함께 쓰는 계정 공용 스킬 (이 저장소에 저장된 것은 아님)

- `youtube-agent` — 훅 공식 21개·채점표·제목 검사표·댓글·채널 진단 (yt-script가 참조)
- `code-2d-video` — 무크레딧 2D 애니메이션 (yt-produce 경로 C)
- `anthropic-skills:youtube-to-agent` — 유튜브 튜토리얼 영상을 스킬로 굽기
- `anthropic-skills:insta-benchmark-architect` — 인스타 벤치마크 해체 (이번 작업의 1단계에 사용)
