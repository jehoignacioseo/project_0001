---
name: yt-produce
description: 승인된 대본(05-scenes.json)을 카메라 없이 영상으로 만드는 스킬. "영상 만들어줘", "/yt-produce <slug>", "제작 들어가", "Higgsfield로 렌더", "내레이션 입혀줘", "초안 보여줘" 같은 요청에 쓴다. Higgsfield(스틸 + 핵심 장면 애니메이션 + 썸네일) · ElevenLabs(한국어 내레이션) · 로컬 ffmpeg 조립기(Ken Burns·자막·BGM)로 1920×1080 롱폼을 만든다. 크레딧 견적을 먼저 내고 게이트 2(저해상도 초안) 승인 후에만 본 생성을 한다. 인스타 캐러셀 「유튜브 자동화」의 3·4단계(Higgsfield MCP 연결 + 카메라 없이 제작)에 해당.
---

# yt-produce — 대본 → 8분 영상 (카메라 없이)

캐러셀 6번 컷의 약속: "대본만 넣으면 일관된 캐릭터 애니메이션, B롤, 보이스오버, 자막까지 바로."
이 스킬은 그 약속을 **크레딧 현실에 맞춰** 세 경로로 나눈다. 기본은 **경로 B(하이브리드)** 다.

## 0. 환경·견적 (매번 첫 단계)

1. 입력: `youtube/episodes/<slug>/05-scenes.json` (yt-script 산출, 게이트 1 통과본). 없으면 멈춘다.
2. 잔액: Higgsfield `balance`, ElevenLabs `account_get_usage`.
3. 견적을 **실측**한다 (2026-11-28 실측값은 참고용, 매번 다시 잰다):

| 생성 | 도구 / 모델 | 실측 단가 | 8분(장면 50개) 기준 |
|---|---|---|---|
| 스타일 키 + 스틸 | `estimate_image_cost` → `seedream_5_5`, `resolution:"1k"`, 16:9 | **1 크레딧/장** | 51 |
| 핵심 장면 애니메이션 | `estimate_video_cost` → `minimax_h3`, 10s, `2K`(유일 옵션) | **20 크레딧/10초** | 4장면 = 80 |
| (비교) `seedance_2_5` 720p 10s | | 70 | 쓰지 않음 |
| (비교) `magi_2` 1080p 10s / `seedance_2_0` fast 720p | | 25 | 대안 |
| 내레이션 | ElevenLabs 커넥터 `creative_generate_speech` (사용자 ElevenLabs 요금제) | Higgsfield 경유 시 `text2speech_v2`+elevenlabs 0.3크레딧/50자 ≈ 8분 90크레딧 | 커넥터 우선 |
| 썸네일 | `seedream_5_5` 2~4장 | 1/장 | 4 |
| **합계(경로 B)** | | | **약 135 Higgsfield 크레딧 + ElevenLabs 약 15,000자** |

   → 잔액 476이면 **3편**. 2편 분량(약 270) 미만이면 사용자에게 알리고 경로 C를 제안한다.
4. 견적표를 사용자에게 보여주고 "이 비용으로 진행할까요?"를 묻는다. **이 답이 없으면 생성 도구를 부르지 않는다.** (yt-autopilot의 게이트 2 전 단계)

## 경로 A — Higgsfield 번들 워크플로 `faceless-video` (완전 애니메이션, 비쌈)

- 세션의 Higgsfield MCP에 `get_workflow_instructions`가 있으면 `{workflow:"faceless-video"}`로 로드해 **그 문서의 절차를 그대로** 따른다(Phase 0 인테이크 → 스타일 키 → 자산 로스터 → 대본 검증 → 10초 블록 생성 → 내레이션 → 조립 → 자막 → 썸네일 → 전달). 모델은 문서가 고정한다: `seedream_5_5` 1k / `minimax_h3` 2K / `text2speech_v2`+elevenlabs.
- 구조: **블록 = 10초, 블록 수 N = 초÷10** (8분 = 48블록). 블록당 20크레딧 → **8분 ≈ 960 크레딧 + 자산·내레이션**. 현재 잔액으로는 불가능하다.
- 그래서 경로 A는 **2분 이하 영상**(12블록 ≈ 300 크레딧) 또는 사용자가 충전 후 "완전 애니메이션으로"라고 명시할 때만 쓴다.
- 워크플로의 인테이크 질문(유형: Explainer/History/Kids/Fairy Tale, 모션 모드: Animated/Still pictures, 스타일 갤러리 `get_presets source="faceless_channel"`, 길이, 비율, 자막, 썸네일, 목소리 `list_voices`)은 한 번에 몰아서 받는다. 한국어 내레이션은 대본이 한국어면 자동 추론된다. 목소리는 `list_voices`에서 한국어 지원 ElevenLabs 보이스를 고른다(기본값 Cillian은 영어 톤).
- 워크플로 문서에는 비용 추정이 없다. **0절의 견적을 먼저 보여준 뒤** 시작한다.

## 경로 B — 하이브리드 (기본): 스틸 50장 + 핵심 4장면 애니메이션 + 로컬 조립

### B-1. 스타일 키 (일관성의 전부)
1. `get_presets source="faceless_channel"` 로 스타일 갤러리를 연다(사용자가 고르거나, 기본 **Editorial Motion Graphics** 계열 = 인스타 캐러셀의 크림+테라코타 플랫 톤과 가장 가깝다). `resolve_explainer_preset(preset_id)` → `media_id`.
2. `generate_image` `model:"seedream_5_5"`, `resolution:"1k"`, `aspect_ratio:"16:9"`, `medias:[{value:<media_id>, role:"image_references"}]`, 프롬프트 = 80~100단어 스타일 공식(팔레트 3색 HEX, 선 두께, 조명, 질감, 금지: 읽을 수 있는 글자·워터마크·사진 질감). 결과 job_id = **style_key**. 공식 문장은 `youtube/episodes/<slug>/style.md`에 저장하고 이후 모든 프롬프트 끝에 **글자 그대로** 붙인다.
3. 반복 캐릭터(마스코트)가 있으면 2:3 캐릭터 시트 1장을 같은 방식으로 만들어 `character` 참조로 쓴다. 실제 인물 얼굴·브랜드 로고·아동 묘사는 금지.

### B-2. 스틸 50장 (장면당 1장, 1크레딧)
- `generate_image_batch` 로 **12장씩** 묶어 요청. 각 항목 `index` = 장면 번호, `model:"seedream_5_5"`, `resolution:"1k"`, `aspect_ratio:"16:9"`, `medias:[style_key(image_references), character?]`, 프롬프트 = `05-scenes.json`의 `visual_prompt_en` + 스타일 공식. `on_screen_text`는 이미지에 넣지 않는다(자막 레이어가 그린다).
- `jobs_wait` (≤12개, timeout 15) → 전부 terminal → `show_generation_by_ids` 한 번. 실패 항목만 재요청(최대 2회).
- 결과 URL을 `curl -fL --retry 3 -o youtube/episodes/<slug>/stills/<id>.png` 로 저장. 12장마다 **스틸 시트**(ffmpeg tile 또는 PIL)를 만들어 사용자에게 보여준다 — 이것이 **게이트 2의 초안**이다(영상 생성 전, 50크레딧 시점).
- 게이트 2에서 스타일이 틀렸다고 하면 B-1부터 다시(스틸 50 재생성 = 50크레딧). 그래서 B-1 직후 스틸 3장만 먼저 뽑아 결을 확인한다.

### B-3. 핵심 장면 애니메이션 (3~5장면, 장면당 20크레딧)
- 대상: 훅(s01~s02), 반전(mood: reveal), 결과 장면, 썸네일에 쓸 장면. `05-scenes.json`에서 `mood` 로 고른다.
- `generate_video_batch`: `model:"minimax_h3"`, `duration:10`, `resolution:"2K"`, `aspect_ratio:"16:9"`, `medias:[해당 스틸 job_id → image_references, style_key]`, 프롬프트 = "SHOT 1 0–2s … HARD CUT … SHOT 5 8–10s" 5컷 구조 + 캐릭터는 말하지 않음 + 환경음만. 글자 생성 금지.
- 저장: `clips/<id>.mp4`. 조립기가 내레이션 길이에 맞춰 자르거나 반복한다.
- 잔액이 모자라면 이 단계를 통째로 생략해도 영상은 완성된다(스틸 Ken Burns만으로).

### B-4. 내레이션 (ElevenLabs 커넥터, 장면당 1파일)
- 목소리: `creative_list_voices languages=["ko"] use_cases=["narrative_story","informative_educational"]`. 2026-11-28 확인한 한국어 후보:
  - 남성 차분 설명: `UWZvT70fpBxNM9yRs92q` (Eden), `AdcQV41LYGWog0GhBtnU` (Han, 경제·다큐 톤), `nbrxrAz3eYm9NgojrmFK` (Min-joon)
  - 남성 밝은 설명: `fRVnc0aOA0UgewWZM2tZ` (Pogo), `PDoCXqBQFGsvfO0hNkEs` (Chris)
  - 여성: `6sE3IP813x7PbtD2KFRF` (Jiyu, 튜토리얼), `z6Kj0hecH20CdetSElRT` (Jennie), `AW5wrnG1jVizOYY7R1Oo` (JiYoung)
  채널 목소리는 **한 번 정하면 바꾸지 않는다**(`youtube/episodes/_channel/voice.lock`에 voice_id 기록).
- `creative_create_flow` 로 플로우 하나 만들고, 장면마다 `creative_generate_speech model_id:"eleven_v4" voice_id:<lock> generations_count:1 flow_id:<flow>` (프롬프트 = `narration` 원문). 먼저 `estimate_only:true`로 총비용을 보고한다. 숫자는 한글로 풀어 쓴다("2.4배" → "이점사 배") — 읽기 오류 방지.
- `creative_get_flow_run_status` 로 완료 확인 → 오디오 URL을 `narration/<id>.mp3` 로 저장. 길이가 12초를 넘는 장면은 대본을 둘로 나눈다(yt-script 5절 규칙).
- 커넥터가 없으면 Higgsfield `generate_audio_batch` `model:"text2speech_v2", variant:"elevenlabs"` + `list_voices`의 한국어 보이스(0.3크레딧/50자).

### B-5. 조립 (로컬, 무료)
```
python3 .claude/skills/yt-produce/scripts/assemble.py youtube/episodes/<slug> \
        --music shorts/pipeline/assets/music_lofi.wav      # 또는 --music 생략
```
- 장면 길이 = 내레이션 길이 + 0.45초(+pre_silence). 스틸은 Ken Burns(줌 인/아웃 교대), 클립은 내레이션 길이에 맞춰 트림·반복.
- 자막: 장면 내레이션 문장을 Pretendard ExtraBold 58px 외곽선 자막으로, `on_screen_text`는 상단 150px 큰 글자로 굽는다(폰트는 `shorts/pipeline/fonts`). BGM은 보이스 아래로 덕킹, 최종 loudnorm −16 LUFS.
- 산출: `final_16x9.mp4`, `timeline.json`(쇼츠 스킬이 씀), `captions.ass`, `poster.jpg`.
- 검수: 첫 30초·반전 구간·마지막 20초 프레임 3장을 뽑아 본다. 자막 잘림, 글자 깨짐, 스틸 왜곡이 있으면 해당 장면만 고치고 다시 조립(조립은 무료).

### B-6. 썸네일
- Higgsfield에 `get_workflow_instructions`가 있으면 `thumbnail-generation` 워크플로에 style_key·훅 문구(`04-package.md`)를 넘긴다. 없으면 `seedream_5_5` 16:9 2장(큰 피사체 하나, 여백 왼쪽 40%) + PIL로 썸네일 문구를 Black Han Sans로 얹는다(`shorts/pipeline/caption_png.py`의 `shout` 스타일 재사용). `thumbnail.jpg` 1280×720.

### B-7. 기록
`youtube/episodes/<slug>/COST.md`: 단계별 크레딧 실측, ElevenLabs 글자 수, 총 소요 시간, 재생성 횟수. `youtube/STATE.md` 잔액 갱신.

## 경로 C — 무크레딧 폴백
- Higgsfield 잔액이 없거나 사용자가 "크레딧 쓰지 마"라고 하면: 계정 스킬 `code-2d-video`(도형 기반 2D 애니메이션, ffmpeg로 굽기)로 장면을 만들거나, 이전 편의 스틸 라이브러리(`youtube/episodes/_library/`)를 재사용해 B-5만 돌린다. 내레이션만 ElevenLabs.
- vidIQ 크레딧이 리셋되면 `vidiq_motion_graphics`(4초당 1크레딧)로 숫자 카운트업·비교 카드 같은 모션그래픽 장면을 보강할 수 있다.

## 게이트 2 — 사용자 승인 지점 정리
1. 견적표(0절) → "진행?" 2. 스틸 3장 결 확인 → "이 톤 맞나요?" 3. 스틸 시트 전체 + 내레이션 샘플 1개 → "본 조립 들어갑니다" (여기까지 약 55크레딧) 4. 애니메이션 4장면(80크레딧)은 3 이후에만.

## 절대 규칙
- 견적·승인 없이 `generate_*` 를 부르지 않는다. 배치는 12개 이하, 실패 항목만 재시도, 같은 요청 중복 제출 금지(타임아웃이면 `jobs_wait`로 먼저 확인).
- 이미지에 읽을 수 있는 글자를 생성시키지 않는다. 한글 타이포는 전부 조립기가 굽는다.
- 실제 인물 얼굴, 브랜드 로고, 아동 캐릭터, 타인의 저작물(벤치 영상 프레임 포함)을 참조 이미지로 넣지 않는다.
- 스타일 공식은 한 편 안에서 글자 하나 바꾸지 않는다. 바꾸면 일관성이 깨진다.
- 최종본은 네이티브 해상도로 전달한다. 업스케일은 사용자가 요청할 때만.
