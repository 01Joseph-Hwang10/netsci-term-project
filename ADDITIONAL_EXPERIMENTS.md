# Additional Validation Experiments

기존 연구의 통계적 타당성과 안정성을 검증하기 위해
세 가지 추가 실험을 진행했습니다.

기존 코드 및 분석 결과는 수정하지 않았으며,
별도의 Python 스크립트, JSON 결과, 그래프를 생성했습니다.

## 1. Era Label Permutation Test

### Motivation

기존 연구에서는 Louvain 커뮤니티와 음악 시대 라벨의
일치도를 Purity, NMI, ARI로 측정했습니다.

그러나 관측된 일치도가 우연보다 높은지 판단하기 위한
무작위 비교 기준이 없었습니다.

### Method

- 기존 weighted graph 및 Louvain 커뮤니티 고정
- 시대 라벨이 존재하는 627개 노드 사용
- 시대별 라벨 개수를 유지하면서 라벨만 무작위로 재배치
- 1,000회 반복하여 Purity, NMI, ARI 측정

### Results

| Metric | Observed | Random Mean | Z-score | p-value |
|---|---:|---:|---:|---:|
| Purity | 0.692185 | 0.396327 | 28.18 | 0.000999 |
| NMI | 0.302979 | 0.012230 | 78.01 | 0.000999 |
| ARI | 0.335966 | 0.000057 | 94.81 | 0.000999 |

1,000회의 무작위 실험 중 실제 관측값에 도달한 경우는
세 지표 모두 한 번도 없었습니다.

따라서 기존 Louvain 커뮤니티와 음악 시대 라벨 사이의
일치도가 무작위 배치보다 유의하게 높음을 확인했습니다.

단, 이 결과는 시대 라벨이 존재하는 627개 노드와
기존 커뮤니티 분류에 한정됩니다.

### Files

- scripts/era_permutation_test.py
- results/era_permutation_test.json
- assets/figures/era_permutation_test.png

## 2. Unweighted Null Model

### Motivation

기존 실제 네트워크에서는 reciprocal link에 가중치 2를
부여했습니다.

그러나 Configuration model에서 사용한 double_edge_swap은
새로운 엣지에 기존 가중치를 자동으로 전달하지 않으며,
ER model에서는 모든 엣지의 가중치가 1입니다.

따라서 실제 네트워크와 null model 사이에
가중치 처리 불일치가 존재합니다.

### Method

- 실제 그래프와 두 null model을 모두 unweighted로 통일
- Nodes: 1,427
- Edges: 18,406
- Configuration model: 각 노드의 degree 유지
- ER model: 노드 수와 엣지 수 유지
- 각 null model 100회 반복
- Configuration model당 184,060회 successful edge swap
- Degree preservation 및 edge overlap 확인

### Results

| Network | Modularity Q | Z-score | p-value |
|---|---:|---:|---:|
| Observed | 0.512639 | - | - |
| Configuration | 0.140322 | 186.32 | 0.009901 |
| ER | 0.174500 | 129.93 | 0.009901 |

- Mean original edge overlap: 15.25%
- Observed weighted modularity: 0.520068
- Observed unweighted modularity: 0.512639
- Weighted communities: 6
- Unweighted communities: 5

가중치를 제거하고 동일한 조건에서 비교하더라도
실제 네트워크의 modularity가 두 null model보다
높게 나타났습니다.

따라서 강한 커뮤니티 구조가 존재한다는 기존 결론은
가중치 처리 방식에만 의존하지 않습니다.

단, 기존 weighted null model 자체를 수정한 것은 아니며,
edge overlap만으로 충분한 randomization을 보장할 수는 없습니다.

### Files

- scripts/null_model_unweighted.py
- results/null_model_unweighted.json
- assets/figures/null_modularity_unweighted.png

## 3. Louvain Stability Test

### Motivation

기존 Louvain 분석은 random seed 42를 사용했습니다.

Louvain은 노드 방문 순서에 따라 다른 커뮤니티 분류를
반환할 수 있으므로, 기존 결과가 특정 seed에 의존하는지
추가로 확인했습니다.

### Method

- 기존 weighted graph 유지
- Resolution = 1.0
- Random seed 0~49
- 총 50회 Louvain 실행
- 전체 1,225개 partition pair의 ARI 계산
- 음악 시대 일치도 및 Beethoven split 확인

### Results

| Metric | Result |
|---|---:|
| Mean modularity | 0.522455 |
| Modularity range | 0.517231 - 0.526129 |
| Mean pairwise ARI | 0.784555 |
| Mean ARI vs. original | 0.776744 |
| Mean era purity | 0.674003 |
| Era purity range | 0.631579 - 0.711324 |
| Mean era NMI | 0.294823 |
| Mean era ARI | 0.324356 |
| Six communities | 45/50 |
| Five communities | 5/50 |
| Beethoven split | 50/50 |

Random seed를 변경해도 modularity는 안정적으로 유지되었으며,
대부분의 실행에서 6개의 커뮤니티가 발견되었습니다.

특히 Ludwig van Beethoven과 Symphony No. 5 문서는
50회 모두 서로 다른 커뮤니티에 속했습니다.

다만 구체적인 커뮤니티 소속은 seed에 따라 달라질 수 있으며,
항상 동일한 partition이 생성되는 것은 아닙니다.

### Files

- scripts/louvain_stability.py
- results/louvain_stability.json
- assets/figures/louvain_stability.png

## Reproduction

Run from the repository root:

    python scripts/era_permutation_test.py --runs 1000
    python scripts/null_model_unweighted.py --runs 100
    python scripts/louvain_stability.py --runs 50

## Suggested Presentation Updates

- Era alignment: Add permutation test results.
- Null model: Explain the original weight inconsistency
  and present the matched unweighted comparison.
- Beethoven split: Add the 50/50 stability result.
- Limitations: Clarify that individual community assignments
  may vary across random seeds.

