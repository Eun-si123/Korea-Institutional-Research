# 피드백 연결 등록부
2026-11-29, 탐색 연구 v0.1. 행은 사건이 아니라 가설적 연결이며 기존 cases.csv와 합산하지 않는다.

direction_hypothesis: increase, decrease, context_dependent 중 하나. 원인의 증가에 대응하는 결과의 가설 방향이며 추정 계수가 아니다.
evidence_status:
- accounting_relation: 정의상 인구 회계 등 관계가 성립하는 경우. 외생적 인과효과 아님.
- reported_relationship: 연구 또는 보고서가 관련성을 제시. 전문·식별 가정·재현 미검토 가능.
- interpretation: 관련 문헌의 설명·해석에서 도출. 직접 측정 아님.
- mixed: 연구 결과·시기·모집단이 달라 일관된 방향을 확정하지 못함.
- untested: 이 연결을 직접 뒷받침할 자료 미확보. source_ids는 공란.

모든 행은 대체 설명 및 후속 검증 질문을 갖는다. 출처는 reviewed 상태의 등록 자료만 참조한다. 출처의 reviewed는 해당 notes의 확인 범위에 한정된다. 반복 순환·효과 크기·정책 유효성을 자동 검증하는 도구가 아니다. 독립·인간 검토 전.
