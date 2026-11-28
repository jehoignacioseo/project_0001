---
name: yt-autopilot
description: 얼굴 없는 유튜브 채널의 하루 운영을 지휘하는 총괄 스킬. "오늘 유튜브 돌려줘", "/yt-autopilot", "자동화 시작", "오늘 할 일", "다음 편 진행해", "채널 상태 알려줘" 같은 요청에 쓴다. yt-research → yt-script → yt-produce → yt-shorts-multiply → yt-publish를 순서대로 부르고, 게이트 2곳에서만 사용자 승인을 받으며, 진행 상황·지표·잔액을 `youtube/STATE.md`에 기록한다. 인스타 캐러셀 「유튜브 자동화」 8번 컷("Opus가 알아서 굴러가는 얼굴 없는 미디어 브랜드")에 해당.
---

# yt-autopilot — 하루 1편 루틴의 지휘자

사용자가 하는 일: 게이트 1(대본), 게이트 2(초안 영상)에서 "좋아요/고쳐요", 그리고 주 1회 방향 결정. 나머지는 이 스킬이 순서대로 돌린다.
전제 문서: `youtube/00-operating-plan.md`(니치·정책·비용), `youtube/STATE.md`(현재 상태).

## 0. 시작할 때 항상

1. `youtube/STATE.md`를 읽고 "지금 단계"의 첫 번째 미완료 항목부터 이어간다. 사용자 몫(채널 개설, 열쇠 등록, 주제 승인)이 비어 있으면 그 항목만 한 줄로 요청하고, **사용자 몫이 아닌 일은 기다리지 않고 진행**한다(예: 열쇠가 없어도 대본·제작은 가능).
2. 잔액 확인: Higgsfield `balance`, vidIQ `vidiq_balance`, ElevenLabs `account_get_usage`. STATE.md 표를 갱신한다.
3. 발행된 영상이 있으면 `yt-publish` 3절(지표 기록)을 먼저 돌린다.

## 1. 하루 순서 (운영 계획서 4절)

| 순서 | 스킬 | 건너뛰는 조건 | 게이트 |
|---|---|---|---|
| ① | `yt-research` | 이번 주 카드가 이미 있고 D절 제안이 남아 있으면 건너뜀 | — |
| ② | `yt-script` | — | **게이트 1**: 대본·제목 3안·썸네일 문구 승인 |
| ③ | `yt-produce` | — | **게이트 2**: 저해상도 초안(또는 스틸 시트) 승인 후 본 렌더 |
| ④ | `yt-shorts-multiply` | 사용자가 "쇼츠 생략"이라 했을 때 | — |
| ⑤ | `yt-publish` | 열쇠 미등록 시: 파일·메타만 `youtube/episodes/<slug>/`에 준비하고 "직접 올리려면 이 순서로"를 안내 | 업로드 전 명시적 "올려" |

게이트에서 사용자가 답하지 않으면 **멈춘다**. 크레딧을 쓰는 단계(③ 본 렌더, ⑤ 업로드)는 추측으로 진행하지 않는다.

## 2. 에피소드 폴더 규약 — `youtube/episodes/<slug>/`

```
01-benchmark-structure.md   벤치 해체 (yt-script)
02-sources.md               출처표
03-script.md                대본 전문
04-package.md               훅 3안·제목 3안·썸네일 문구·설명란·챕터·태그
05-scenes.json              장면 분할 (yt-produce 입력)
stills/ clips/ narration/   생성 자산 (yt-produce)
final_16x9.mp4              롱폼 (yt-produce)
thumbnail.jpg
shorts/<slug>-A.mp4 …       쇼츠 3개 + meta.json (yt-shorts-multiply)
publish.json                발행 메타·video id (yt-publish)
COST.md                     이 편에 쓴 크레딧·달러 실측 (yt-produce가 씀)
```
`slug`는 `YYYYMMDD-주제영문-3단어` (예: `20261201-ai-datacenter-power`). 생성 자산(stills/clips/narration/mp4)은 .gitignore 대상이고, md·json만 커밋한다.

## 3. 주간 루틴 (매주 월요일)

- `yt-research`를 새 키워드 1~2개 포함해 돌리고, 지난주 지표가 가장 좋았던 편의 **같은 구조 다른 주제**를 D절 1순위로 둔다.
- STATE.md 「지표」에서 평균 대비 3배 편이 있으면 48시간 안에 후속편을 끼워 넣는다(운영 계획서 5절).
- 잔액이 2편 분량 미만(Higgsfield 약 250 크레딧)이면 사용자에게 충전 여부를 묻고, 그동안은 `yt-produce`의 **무크레딧 경로**(스틸 재사용 + 모션그래픽)로 전환한다.

## 4. 예약 실행으로 돌릴 때

사용자가 "매일 아침 자동으로"라고 하면 이 세션의 예약 작업 도구로 **평일 09:00 KST** 에 "yt-autopilot: 오늘 루틴 시작"을 등록한다. 예약 실행도 게이트 규칙은 같다. 게이트에서 멈춘 상태는 STATE.md에 "⏸ 게이트 1 대기: <slug>"로 남겨 사용자가 폰에서 보고 답할 수 있게 한다.

## 5. 보고 형식 (하루 끝)

```
오늘: <slug> — 대본 ✅ / 제작 ✅(크레딧 118) / 쇼츠 3 ✅ / 발행 예약 12-01 09:00 ✅
어제 지표: 조회 1,240 · 지속률 38% ⚠ → 다음 편 훅 공식 교체(경고형→리빌형)
잔액: Higgsfield 358 · vidIQ 3 · Apify $0.21 사용
내일 필요한 것: 없음 / <사용자 몫 한 줄>
```

## 절대 규칙

- 게이트 없이 크레딧·업로드를 쓰지 않는다. "알아서 해"라는 말은 **방향 결정**에 대한 위임이지 결제 위임이 아니다. 단, 사용자가 명시적으로 "게이트 없이 끝까지"라고 하면 그 하루에 한해 생략한다.
- 하루 롱폼 1편 + 쇼츠 3개 상한.
- 운영 계획서 7절(표절 금지·비진정성 정책·AI 표시·출처·저작권·수익 홍보 금지)은 모든 하위 스킬에 우선한다.
- STATE.md는 매 단계 끝에 갱신한다. 세션이 끊겨도 다음 세션이 STATE.md만 읽고 이어갈 수 있어야 한다.
