# data-analysis-4

Python으로 배우는 데이터 분석 실습 기록.
기본 문법에서 시작해 NumPy 배열 연산, 제조 현장 센서 데이터의 이상 탐지까지 단계별로 정리했습니다.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white)
![CSV](https://img.shields.io/badge/Data-CSV-4B5563?style=flat-square)

---

## 구성

| 단계 | 파일 | 내용 |
|:--|:--|:--|
| 01 | `01_데이터분석이란.py` | 데이터 분석의 개념과 CSV 읽기 |
| 02 | `02_Numpy_배열과_묶음계산.py` | NumPy 배열, 한 번에 계산하기 |
| 03 | `03_Numpy_센서데이터와_이상탐지.py` | 센서 데이터에서 이상값 찾기 |

### 연습 문제

| 난이도 | 파일 |
|:--|:--|
| 초급 20문제 | `01_초급_문제.py` |
| 중급 20문제 | `02_중급_문제.py` |
| 고급 20문제 | `03_고급_문제.py` |

### 폴더

```
.
├── data/    실습용 데이터셋 (CSV, 로그, 설정 파일)
├── 실습/    날짜별 실습 코드
└── *.py     단원별 학습 코드와 연습 문제
```

## 데이터

`data/` 폴더에는 제조 공정 중심의 데이터가 들어 있습니다.

- 프레스, ICT 검사, 절삭 공구(MCT)
- 다이캐스팅, 유압 설비, 사출 성형
- 용접, 열처리, 압축기
- 예지보전용 샘플 (AI4I, C-MAPSS)

## 실행

```bash
pip install numpy
python 01_데이터분석이란.py
```

스크립트는 실행 위치와 관계없이 `data/` 폴더를 찾도록 작성되어 있습니다.
