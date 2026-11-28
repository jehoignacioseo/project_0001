---
name: yt-shorts-multiply
description: 완성된 8분 롱폼(16:9 MP4)에서 쇼츠·릴스·틱톡용 세로 클립 3개(9:16, 30~55초)를 잘라 자막·훅 밴드·엔드카드를 입히는 스킬. "쇼츠로 잘라줘", "/yt-shorts-multiply <에피소드>", "숏폼 3개 뽑아줘", "릴스 버전", "이 영상 세로로" 같은 요청에 쓴다. 기본은 ffmpeg + `shorts/pipeline` 자체 렌더러(무료), vidIQ 크레딧이 있으면 `vidiq_generate_clips`로 자동 선별도 가능. 인스타 캐러셀 「유튜브 자동화」의 5단계(숏폼으로 몇 배 불리기)에 해당.
---

# yt-shorts-multiply — 롱폼 1편 → 숏폼 3개

캐러셀 7번 컷: "8분 영상을 쇼츠·릴스·틱톡으로 자릅니다. 쇼츠가 RPM 높은 롱폼으로 트래픽을 몰아줍니다."
쇼츠는 수익이 아니라 **롱폼으로 보내는 입구**다. 그래서 모든 클립은 "전체 영상은 채널에"로 끝난다.

## 0. 입력

- `youtube/episodes/<slug>/final_16x9.mp4` (yt-produce 산출물)
- `youtube/episodes/<slug>/05-scenes.json` (장면별 `t_start`, `narration`) — 이게 있으면 자막을 음성 인식 없이 정확히 붙일 수 있다.
- `youtube/episodes/<slug>/narration.wav` 또는 final 영상의 오디오

## 1. 클립 3개 고르기 (사람이 고르는 기준을 그대로)

| 클립 | 역할 | 어디서 자르나 | 길이 |
|---|---|---|---|
| A **훅 클립** | 롱폼 훅 그대로 → 궁금증만 남기고 끊기 | 00:00~ (훅+약속 블록) | 30~40초 |
| B **반전 클립** | 롱폼 4:30 부근 반전 블록. 앞뒤 맥락 한 문장 추가 자막 | 반전 장면 ±20초 | 40~55초 |
| C **숫자 클립** | 가장 센 수치 비교 한 개 ("A 2,800원 vs B 35,000원" 류) | 문제 블록 또는 전개 블록 | 30~45초 |

고르는 법: `05-scenes.json`에서 `mood: reveal` 장면(반전)과 `on_screen_text`에 숫자가 있는 장면을 찾는다. 세 클립이 같은 블록에서 나오면 안 된다.
vidIQ 크레딧이 20 이상이면 `vidiq_generate_clips videoUrl=<유튜브 링크 또는 uploadedVideoUrl> clipDuration=45 captionStyle="Loud & Clear" videoLanguage=ko prompt="가장 놀라운 반전과 숫자 비교"`로 후보를 받아 비교해도 된다(분당 9크레딧). 기본 경로는 무료인 아래 방식.

## 2. 세로 변환 + 자막 (shorts/pipeline 재사용)

롱폼은 16:9이므로 세로 변환은 두 가지 중 하나:
- **센터 크롭+줌**(기본): 피사체가 가운데인 설명형 장면에 맞다. `shorts/pipeline/render.py`가 가로 원본 → 쇼츠일 때 센터 크롭을 지원하고, `episode.json` 세그먼트에 crop 창과 zoom을 줄 수 있다(`shorts/pipeline/episode_schema.md`).
- **상하 밴드형**: 원본을 가운데 contain하고 위에 훅 제목 밴드, 아래 자막 밴드. 차트·UI 목업처럼 가장자리 정보가 중요한 장면용. render.py의 고정 타이틀/하단 밴드 옵션을 쓴다.

절차:
1. `shorts/work/<slug>-A/episode.json` 작성 — 스키마는 `shorts/pipeline/episode_schema.md`. `segments[].src`는 롱폼 MP4, `in/out`은 1절에서 고른 구간, `captions`는 `05-scenes.json`의 `narration`을 절 단위로 쪼개 `t`(세그먼트 기준 초)·`d`를 채운다(렌더러가 절 경계에서 줄바꿈). 스타일: 훅 문장은 `shout`, 숫자는 `price`, 나머지 `pop`.
2. 상단 타이틀 밴드 텍스트 = 썸네일 문구(`04-package.md`)와 같은 큰 숫자 하나.
3. `next`/`cta`: `cta: "전체 영상은 채널에 ▶"`, `next`는 비워 둔다(엔드카드가 NEXT 줄을 자동 생략).
4. 렌더: `python3 shorts/pipeline/render.py shorts/work/<slug>-A/episode.json --shorts --out youtube/episodes/<slug>/shorts/`
5. B, C 반복. 결과 파일명 `<slug>-A.mp4`, `-B.mp4`, `-C.mp4`.
6. 각 클립 첫 프레임을 `ffmpeg -ss 0.5 -i ... -frames:v 1`로 뽑아 사용자에게 보여준다(자막 잘림·크롭 확인).

## 3. 메타데이터 (`youtube/episodes/<slug>/shorts/meta.json`)

클립마다: 제목(롱폼 제목과 다른 각도, 40자 이내, `#Shorts` 자동 추가), 설명 첫 줄 = 롱폼 링크(발행 후 yt-publish가 채움), 해시태그 3개, 고정 댓글 문구("전체 영상 👉 <링크>").
플랫폼별: 유튜브 쇼츠(이 파이프라인이 업로드), 인스타 릴스·틱톡은 같은 파일을 사용자가 앱에서 올리거나 `vidiq_instagram_publish_reel`(연결돼 있을 때)로 올린다.

## 4. 끝내는 말

3개 썸네일 프레임 + 제목을 보여주고 "이대로 예약 올릴까요?"로 닫는다. 승인되면 `yt-publish`가 12:00 / 18:00 / 다음날 08:00으로 예약한다.

## 절대 규칙

- 클립에 롱폼의 결론을 넣지 않는다 (끝까지 말하면 롱폼으로 안 간다). 질문이나 숫자에서 끊는다.
- 자막은 `05-scenes.json`의 원문을 쓴다. 음성 인식으로 다시 받아쓰지 않는다(오타·비용).
- 외부 음악 금지. 롱폼의 오디오(내레이션 + 자체 BGM)만 쓴다.
- 한 편당 쇼츠는 3개까지. 더 만들면 채널이 쇼츠 채널로 분류돼 롱폼 노출이 줄어든다.
