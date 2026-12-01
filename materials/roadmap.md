# Network Science Term Project Roadmap

## A Wikipedia Neighborhood — 준비 계획

> **Network Science · Term Project · 최종 발표: 12/9 (12분 슬라이드)**

---

## 1. 프로젝트 개요

| 항목 | 내용 |
|---|---|
| 네트워크 | A Wikipedia neighborhood |
| 규모 | 200–2,000 pages |
| Edge | 하이퍼링크 (**directed**) |
| 데이터 | 직접 수집 (two-hop crawl, ~30줄 Python) |
| 핵심 질문 | Which page is most important to your topic but least linked-to? |
| Null model | 동일 크기 네트워크를 uniform random attachment로 성장 → 허브 극단성 비교 |

**핵심 포인트**: 방향성 그래프이므로 **PageRank와 raw in-degree가 불일치**하며,
이 불일치를 설명하는 것이 프로젝트의 중심이다.

### 4가지 최소 요구사항 (REQ 1–4)

1. **시각화** — 구조가 보이는 그림 1장 (hairball 금지, 필요시 필터/샘플링)
2. **네트워크 지표** — 질문에 필요한 것만 (degree 분포, clustering, 경로 길이, 중심성 등), 정확히 보고
3. **Null model 비교** — 속성 일부 고정 + 나머지 파괴. **100회 이상 실행 → 히스토그램 + 관측값 표시 + z-score** (3문장 + 그림 1장)
4. **해석** — 비교가 실제 시스템에 대해 말하는 것. **채점 비중 최대**

---

## 2. 일정 (12/9 발표 목표)

| 기간 | 작업 | 산출물 |
|---|---|---|
| ~11/26 | 시드 후보 100개 링크 수 측정 (`scripts/select_seeds.py`) | `seeds.csv` |
| 11/26–30 | **Phase 1**: 시드 확정 + 질문 한 줄 고정 | 확정된 시드 1개 |
| 12/1–2 | **Phase 2**: 크롤러 작성 & 크롤 실행 | edge list CSV + 메타데이터 |
| 12/3–5 | **Phase 3**: 기초 지표, PageRank vs in-degree scatter, 케이스 스터디 | 분석 노트북 + 핵심 그림 |
| 12/6 | **Phase 3b**: Null model ≥100회 + z-score | 히스토그램 그림 |
| 12/7–8 | **Phase 4**: 슬라이드 제작 (10–12장) + 리허설 (12분 타임 체크) | 발표 PPT 최종본 |
| **12/9** | **최종 발표 (12분)** | — |

---

## 3. Phase별 실행 계획

### Phase 1 — 설계 결정

- [ ] **시드 문서 선정** (성공의 절반)
  - 주제가 명확하고 링크가 의미를 갖는 주제 (예: `Graph theory`, `Black holes`, `Seoul`)
  - 너무 광범위하면 2-hop이 수만 개로 폭발 → **사전에 in/out-link 수를 세어 200–2,000 범위 확인**
  - 배경지식이 있는 주제 → REQ 4(해석)에서 유리
- [ ] **질문 한 줄 고정**
  - 예: *"PageRank 상위인데 in-degree는 낮은 문서들은 무엇이고, 왜 그런가?"*

### Phase 2 — 데이터 수집

- [ ] **MediaWiki API 크롤러 작성**
  - `action=query&prop=links` / `list=linkshere`, `pllimit=500`
  - redirect 처리, rate limit 준수, 중복 제거
- [ ] **방향 정의 명확화 및 문서화**
  - 시드 out-links → 1-hop → 각 문서 out-links → 2-hop
  - 수집된 노드 집합 **내부의** 링크만 edge로 채택할지 결정 + 정당화
- [ ] **산출물**: `(source, target)` edge list CSV + 수집 메타데이터 (날짜, 필터 규칙)
- [ ] **로드 가능한 edge list 확보 필수**

### Phase 3 — 분석

- [ ] **기초 지표** (NetworkX): in/out-degree 분포 분리, clustering, 평균 경로 길이, density
- [ ] **핵심 그림**: PageRank vs in-degree scatter plot — 프로젝트의 심장
- [ ] **케이스 스터디**: "중요한데 덜 링크된" 문서 1–2개를 실제 열어보고 **왜** 그런지 서사 설명 (최근 문서, 링크 우회, 토막글 등)
- [ ] **Null model 분석**
  - 동일 노드 수 uniform random attachment 성장 모델 vs 실제 degree 분포 비교
  - 필요시 configuration model 병행 (degree 고정)
  - **≥100회 실행, 히스토그램 + z-score 보고**

### Phase 4 — 최종 발표

- [ ] Null model 비교 그림이 발표에 반드시 포함되도록 하고, 결과 이상의 **"왜"** 를 설명할 것

---

## 4. 12분 발표 슬라이드 구성 (10–12장)

| # | 슬라이드 | 내용 | 분량 |
|---|---|---|---|
| 1 | 제목 | 질문 한 줄 | 0.5분 |
| 2 | 데이터 | 시드 선택 이유 & 크롤 규칙 | 1.5분 |
| 3 | 시각화 | 읽을 수 있는 네트워크 그림 1장 | 1.5분 |
| 4 | 기초 지표 | degree 분포, density, 경로 길이 | 1.5분 |
| 5 | **핵심 그림** | PageRank vs in-degree scatter | 2분 |
| 6 | 케이스 스터디 | "중요한데 덜 링크된" 문서 1–2개 | 2분 |
| 7 | Null model | 히스토그램 + z-score | 2분 |
| 8 | 해석 | 실제 시스템에 대한 의미 | 1.5분 |
| 9 | 한계 & 배운 점 | 정직한 negative result도 풀점 가능 | 0.5분 |

---

## 5. 체크리스트 요약

- [ ] 시드 문서 확정 (2-hop 크기 200–2,000 확인)
- [ ] 크롤러 작성 → edge list CSV
- [ ] 분석: 지표 + PageRank/in-degree scatter + 케이스 스터디
- [ ] Null model ≥100회 + z-score 보고
- [ ] 12분 발표 PPT
