"""수업 중 예측과 관찰을 먼저 하고 해설을 확인하기 위한 공통 함수."""
import pandas as pd
from .course import run

_QUIZ_KEYS = {1: 'ABBAB', 2: 'ABBAA', 3: 'BAABB'}
_CASES = {
    'A': ('quat', '회전 순서 오독', 'Encoder의 방향 6D', 'xyzw와 wxyz 구분'),
    'B': ('order', '관절 순서 변환 누락', '관절별 목표각', '이름과 인덱스 대조'),
    'C': ('history', '관측 이력 역전', 'Decoder 입력', '오래된 값부터 연결'),
    'D': ('scale', '배율 생략', '목표각의 크기', '관절별 scale 적용'),
}


def grade(day, answers):
    """틀린 문항 번호만 반환합니다. 입력 형식이 다르면 None을 반환합니다."""
    answers = answers.strip().upper()
    if len(answers) != len(_QUIZ_KEYS[day]) or not set(answers) <= set('AB'):
        return None
    return [i for i, (a, b) in enumerate(zip(answers, _QUIZ_KEYS[day]), 1) if a != b]


def run_cases(lab, motion, n):
    return {key: run(lab, motion, n, error=row[0]) for key, row in _CASES.items()}


def diagnosis():
    return pd.DataFrame(
        [row[1:] for row in _CASES.values()], index=list(_CASES),
        columns=['변경 조건', '처음 확인할 값', '복구 방법'])
