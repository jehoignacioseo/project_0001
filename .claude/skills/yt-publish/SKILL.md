---
name: yt-publish
description: 완성된 롱폼·쇼츠를 유튜브에 예약 업로드하고(제목·설명란·챕터·태그·썸네일·AI 표시), 다음날 지표를 기록하는 스킬. "올려줘", "/yt-publish <에피소드>", "예약 발행", "내일 9시로 잡아줘", "어제 지표 기록해줘", "업로드 세팅 어떻게 해" 같은 요청에 쓴다. `shorts/pipeline/upload.py`(YouTube Data API, 재개 가능 업로드)와 `stats.py`를 재사용한다. 업로드 열쇠(YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN)는 환경 비밀에서만 읽고 채팅에 절대 노출하지 않는다.
---

# yt-publish — 예약 발행 + 지표 기록

## 0. 환경 확인

1. `env | grep -c "^YT_"` 가 3이 아니면 멈추고 사용자에게 `shorts/04-youtube-setup.md`(25분, 클릭 단위 안내)를 가리킨다. 열쇠 값을 묻거나 받아 적지 않는다. 열쇠는 환경의 비밀(시크릿)로 등록하게 한다.
2. `python3 -c "import requests"` 확인.
3. 에피소드 폴더 `youtube/episodes/<slug>/`에 `final_16x9.mp4`, `04-package.md`, `thumbnail.jpg`(없으면 yt-produce가 만든 포스터 프레임), `shorts/*.mp4` + `shorts/meta.json`이 있는지 확인.

## 1. 메타데이터 확정 (`youtube/episodes/<slug>/publish.json`)

`04-package.md`에서 가져온다. 발행 전에 아래 규칙으로 한 번 더 다듬는다.

- **제목**: 3안 중 사용자가 고른 것. 30자 이내, 숫자 앞쪽, 물음표는 하나까지. `youtube-agent` 제목 검사표 통과.
- **설명란** (첫 2줄이 검색·클릭을 결정):
  ```
  <훅과 다른 각도의 한 문장>
  <이 영상이 끝나면 얻는 것 한 문장>

  ⏱ 챕터
  00:00 <훅>
  00:45 <문제>
  02:30 <1단계…>
  ...

  📚 출처
  - <02-sources.md의 1차 출처 3~6개>

  이 영상의 내레이션과 일부 이미지는 AI 도구로 제작했습니다.
  #태그1 #태그2 #태그3
  ```
- **태그**: 10개 (한국어 7 + 영어 3). 검색어 그대로("AI 데이터센터", "전기요금 인상 이유").
- **카테고리**: Science & Technology(28) 또는 Education(27).
- **AI 표시**: 업로드 API에는 합성 콘텐츠 플래그 필드가 없으므로, 업로드 후 YouTube Studio에서 "변경되거나 합성된 콘텐츠 → 예"를 사용자가 한 번 체크해야 한다. 발행 보고에 이 한 줄을 항상 포함한다.
- **공개 범위**: 항상 `--privacy private --publish-at <ISO UTC>` 로 예약. 바로 공개하지 않는다.

## 2. 업로드 명령

롱폼 (다음날 09:00 KST = 전날 00:00 UTC):
```
python3 shorts/pipeline/upload.py youtube/episodes/<slug>/final_16x9.mp4 \
  --title "<제목>" --description-file youtube/episodes/<slug>/description.txt \
  --tags "태그1,태그2,..." --privacy private --publish-at 2026-12-01T00:00:00Z \
  --thumbnail youtube/episodes/<slug>/thumbnail.jpg
```
쇼츠 3개 (당일 12:00 / 18:00 KST, 다음날 08:00 KST → UTC로 03:00 / 09:00 / 23:00):
```
python3 shorts/pipeline/upload.py youtube/episodes/<slug>/shorts/<slug>-A.mp4 \
  --title "<쇼츠 제목>" --description "<첫 줄: 전체 영상 👉 https://youtu.be/<롱폼ID>>" \
  --tags "..." --privacy private --publish-at <UTC> --shorts
```
- 롱폼을 먼저 올려 video id를 받고, 그 링크를 쇼츠 설명란 첫 줄에 넣는다 (쇼츠 → 롱폼 유입 장치).
- `upload.py`는 성공 시 video id를 출력하고 `shorts/work/uploads.csv`에 행을 추가한다. 그 id를 `publish.json`에 기록한다.
- 업로드 실패(403 quota, 401)는 원문 오류를 그대로 보고하고 재시도는 1회만.

## 3. 지표 기록 (매일 아침, yt-autopilot 09:00 단계)

```
python3 shorts/pipeline/stats.py            # 업로드된 전 영상 조회수·좋아요·댓글 → work/stats.csv, 채널 구독자 → channel.csv
```
- 결과를 `youtube/STATE.md`의 「지표」 표에 옮겨 적는다: 날짜, 영상, 24h 조회수, 72h 조회수, 좋아요율, 댓글 수, 구독 증가.
- 시청 지속률·CTR은 Data API로 안 나온다. 사용자가 YouTube Studio 화면(또는 vidIQ `vidiq_channel_analytics`, 크레딧 있을 때)에서 두 숫자만 불러주면 같이 적는다.
- 운영 계획서 5절의 규칙(지속률 40% 미만 2편 연속 → 훅 공식 교체 등)에 걸리면 STATE.md 「다음 편 조정」에 한 줄로 적는다.

## 4. 끝내는 말

"롱폼 <제목> → <날짜 시각 KST> 예약 (id …), 쇼츠 3개 → … 예약. YouTube Studio에서 'AI 생성 콘텐츠' 체크 한 번 부탁드립니다." 형식으로 한 줄 보고. 예약 시각과 id 외에는 보고하지 않는다.

## 절대 규칙

- 열쇠 값을 채팅·파일·커밋에 쓰지 않는다. `data/`, `shorts/work/`는 .gitignore 대상이다.
- 사용자 승인(게이트 2 통과) 없이 업로드하지 않는다. 승인은 "올려", "예약해", "발행" 같은 명시적 말이어야 한다.
- 하루 롱폼 1편 + 쇼츠 3개를 넘기지 않는다 (신규 채널 스팸 판정 회피).
- 설명란에 외부 링크는 출처 링크만. 제휴·구매 링크는 넣지 않는다(수익화 심사 전).
