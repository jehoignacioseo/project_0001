---
name: yt-research
description: 얼굴 없는 유튜브 채널용 리서치 에이전트. "이번 달 터진 영상 찾아줘", "리서치 돌려줘", "/yt-research [키워드]", "이번 주 주제 뽑아줘", "벤치마크 영상 대본 가져와" 같은 요청에 쓴다. 이번 달 조회수 50만+ 또는 채널 구독자 대비 수십 배 터진 영상을 Apify(기본) 또는 vidIQ(크레딧 있을 때)로 찾고, 자막(대본)을 확보해 `youtube/research/`에 리서치 카드로 저장한다. 인스타 캐러셀 「유튜브 자동화」의 1단계(리서치 에이전트)에 해당.
---

# yt-research — 터진 영상 찾기 + 대본 확보

목표 한 줄: **"채널 힘이 아니라 포맷이 터뜨린" 얼굴 없는 영상**을 매주 3~7편 찾고, 그 대본을 확보해 `yt-script`에 넘긴다.
운영 전제는 `youtube/00-operating-plan.md`(니치·정책)를 따른다.

## 0. 환경 확인 (매번 첫 단계, 사용자에게는 보고하지 않음)

1. `vidiq_balance` — 10 크레딧 이상이면 **경로 A(vidIQ)**, 아니면 **경로 B(Apify)**. (vidIQ outliers는 5, transcript는 5 크레딧.)
2. 오늘 날짜로 `youtube/research/YYYY-MM-DD-runN.md`가 이미 있으면 N을 올린다.
3. 사용자가 키워드를 주지 않았으면 `youtube/00-operating-plan.md` 2절의 니치 키워드 세트를 쓴다:
   - 한국어: `AI 에이전트 쉽게 설명`, `클로드 활용법`, `반도체 쉽게 설명`, `AI 데이터센터`, `돈의 역사 다큐`
   - 영어: `AI agents explained`, `how data centers work`, `AI bubble explained`, `semiconductors explained`
   - 지난 리서치 카드의 D절(주제 제안)과 겹치지 않게 키워드 1~2개는 매주 교체한다.

## 1. 경로 A — vidIQ (크레딧 있을 때, 가장 정확)

```
vidiq_outliers  keyword=<키워드>  contentType=long  publishedWithin=thisMonth
                minViews=100000  minEngagementRate=0.02  sort=breakoutScore  limit=20
                language=ko (한국어 키워드) / en (영어 키워드)
```
- `breakoutScore`가 바로 "채널 평균 대비 몇 배"다. 10 이상을 1순위로 둔다.
- 얼굴 없는 영상인지 썸네일·제목으로 판단이 안 되면 `vidiq_get_images`로 썸네일을 본다(사람 얼굴 클로즈업이면 제외하지 않되 "토킹헤드"로 표기).
- 대본: `vidiq_video_transcript videoId=<id>` (한국어 영상은 `language=ko`). 결과를 `youtube/research/transcripts/<id>.txt`에 저장.

## 2. 경로 B — Apify (기본 경로, 1회 $0.1~0.2)

### 2-1. 검색 (조회수·날짜·구독자까지 한 번에)
```
call-actor  actor=delicious_zebu/youtube-video-scraper-by-keyword
  input={ "search_keywords":[...키워드 5개 이내], "max_results":20, "type":"videos",
          "upload_date":"this_month", "duration":"3_to_20", "sort_by":"popularity",
          "country":"KR", "fetch_video_details":true }
  callOptions={ "maxTotalChargeUsd":0.3, "timeout":600 }   waitSecs=45
```
- 영어 키워드만 돌릴 때는 `country:"US"`. 둘 다 필요하면 두 번 돌린다.
- 결과는 `get-dataset-items datasetId=<id> clean=true limit=100 fields=search_keyword,rank,title,publisher,view_count_exact,like_count,published_at_exact,duration_seconds,video_id,channel_subscriber_count,video_category,channel_country,description`
- 받은 JSON 배열을 `youtube/research/raw/YYYY-MM-DD-search.json`에 그대로 저장한 뒤:
```
python3 .claude/skills/yt-research/scripts/rank_outliers.py youtube/research/raw/YYYY-MM-DD-search.json \
        --min-views 100000 --min-score 3 --top 10 --json youtube/research/raw/YYYY-MM-DD-top.json
```
- 스크립트가 **배수(조회수 ÷ 구독자)** 로 정렬하고, "돈 버는 법·수강·매각" 류 홍보 영상에 ⚠ 표시를 단다(운영 계획서 7-6 규칙으로 제외).

### 2-2. 대본
```
call-actor  actor=johnvc/YoutubeTranscripts
  input={ "youtube_url":[...상위 3~5편 URL], "languages":["ko","en"], "transcript_type":"any",
          "output_formats":["text"], "include_metadata":true }
  callOptions={ "maxTotalChargeUsd":0.1 }
```
- `get-dataset-items fields=video_id,title,channel_name,view_count,video_duration_seconds,language_code,text`
- 자막이 없는 영상은 결과에 안 나온다. 그 영상은 카드 E절에 "자막 없음 → vidIQ 리셋 후 재시도"로 적고 넘어간다. **절대 영상을 다운로드하거나 음성 인식으로 우회하지 않는다**(비용·저작권).
- `supreme_coder/youtube-transcript-scraper`는 언어 지정이 안 돼 한국어 영상이 전부 실패한다. 쓰지 않는다.

## 3. 리서치 카드 쓰기 — `youtube/research/YYYY-MM-DD-runN.md`

형식은 `youtube/research/2026-11-28-run1.md`를 그대로 따른다. 다섯 절:

- **A. 구조를 빌릴 1순위 후보** — 표: 제목(링크) · 채널(구독) · 조회수 · 배수 · 길이 · **왜 터졌나(가설)**. 가설은 반드시 `youtube-agent` 스킬의 훅 공식 21개 이름으로 적는다(시계형, 통념 뒤집기, 실수 지목, 스택형, 리빌형, 경고형…).
- **B. 참고만** — 대형 채널(구독 100만+) 영상. 주제 트렌드 신호로만 쓴다.
- **C. 버린 것** — 홍보성, 토킹헤드 전용, 정책 위반 소지. 한 줄 이유.
- **D. 이번 주 주제 제안 3개** — 각각 "어느 후보의 구조 + 어떤 한국 각도 + 1차 자료는 무엇"의 세 요소를 반드시 쓴다. 같은 주제의 한국어 영상이 이미 10만+ 뷰로 있으면 각도를 바꾼다.
- **E. 대본 확보 현황** — 저장 경로 또는 실패 사유.

## 4. 끝내는 말

카드 경로와 D절의 3개 제안을 보여주고 **"어느 주제로 대본 쓸까요? (번호 또는 '1순위로')"** 로 닫는다. 사용자가 이미 "알아서"라고 했으면 1순위로 `yt-script`를 바로 시작한다.

## 절대 규칙

- 자막은 **구조 분석용**이다. 문장을 우리 대본으로 옮기지 않는다 (yt-script가 지킨다).
- 수치(조회수·구독자)는 도구가 돌려준 값만 쓴다. 추정치는 "추정"이라고 적는다.
- 홍보·수강 모집형 영상은 아무리 조회수가 높아도 후보에 넣지 않는다.
- 한 번의 리서치에 Apify $0.5 또는 vidIQ 40 크레딧을 넘기지 않는다. 넘길 것 같으면 키워드를 줄인다.
