# youtube/ — 얼굴 없는 유튜브 자동화 작업 폴더

인스타 캐러셀 「월 1000만원 버는 유튜브 채널 만드는 법」의 5단계를 이 저장소의 스킬로 옮긴 것.
먼저 `00-operating-plan.md`를 읽고, 매일은 `/yt-autopilot`으로 시작한다.

| 경로 | 내용 |
|---|---|
| `00-operating-plan.md` | 니치·수익 모델·하루 루틴·지표 규칙·비용·정책. 모든 스킬의 상위 문서 |
| `STATE.md` | 지금 단계, 잔액, 지표, 에피소드 목록. yt-autopilot이 매일 갱신 |
| `research/` | 리서치 카드(`YYYY-MM-DD-runN.md`), `raw/`(Apify 원본 JSON), `transcripts/`(벤치 자막, 구조 분석 전용) |
| `scripts/` | (예비) 대본 템플릿·말투 프로필 |
| `episodes/<slug>/` | 편별 산출물. md·json만 커밋, 영상·음성은 로컬 |

스킬 (`.claude/skills/`):

| 스킬 | 캐러셀 단계 | 한 줄 |
|---|---|---|
| `yt-research` | ① 리서치 에이전트 | 터진 얼굴 없는 영상 찾기 + 자막 확보 (Apify / vidIQ) |
| `yt-script` | ② 대본 업그레이드 | 구조만 빌린 8분 한국어 오리지널 대본 + 장면 JSON |
| `yt-produce` | ③④ Higgsfield 제작 | 스틸 + 핵심 장면 애니메이션 + 한국어 내레이션 + 자막 → MP4 |
| `yt-shorts-multiply` | ⑤ 숏폼 | 롱폼에서 쇼츠 3개 |
| `yt-publish` | 결과 | 예약 업로드 + 지표 기록 |
| `yt-autopilot` | 전체 | 하루 루틴 지휘, 게이트 2곳 |

계정 공용 스킬 중 함께 쓰는 것: `youtube-agent`(훅 공식 21개·채점표·제목 검사표), `code-2d-video`(무크레딧 2D 애니메이션 폴백), `anthropic-skills:youtube-to-agent`(튜토리얼 영상을 스킬로 굽기).
