# Dataset protocol

The initial CSV is a header-only template, not collected evidence. Unit of analysis: one documented institutional event or correction episode (define in a study protocol). Keep case IDs stable; multiple sources can support a case. Separate observation date from publication date. Do not store private identifying details. Missing data must be explicit. Rates require a defined denominator. Use UTF-8 CSV; maintain a data dictionary and provenance. Before release, check duplicate events, links, legal status, contradictions, privacy and reproducibility.

## 시범 등록 사례 (2026-11-28)
C001은 항소심 판결이 다루는 보호의무 위반 사건, C002는 합동감독 교정 에피소드다. 서로 다른 단위이므로 사건 수나 부패율로 합산하지 않는다. 날짜는 원문 정밀도에 맞춰 YYYY-MM 또는 YYYY-MM-DD로 기록하며 모르는 날짜는 공란(미확인)이다. confirmed는 출처에서 해당 기록의 존재를 확인했다는 뜻이지 독립적 사실 검증이나 확정 유죄가 아니다. 출처별 수치는 evidence/observations.csv를 참조한다. 두 기록 모두 인간 검토 전 시범 코딩이다.

[2026 폐지 판정 사업 데이터셋](budget_closure_2026.md) — 해당 등급 3건 전사; 기존 사건 등록부와 다른 단위.

[피드백 연결 등록부](feedback_edges.md) — 15개 가설 연결, 증거 상태 및 경쟁 설명.

2026-11-29: C003 입장권 부정거래, C004 임신 사전건강관리 권고 후속 사례 추가. 목적 표집이며 전체 이행률 추정 불가.

[2024년 9월 공개 권고 코호트](recommendations_2024_09.md) — 게시물 단위 3건, 사례 등록부와 합산 금지.
