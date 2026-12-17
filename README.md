# SONIC으로 사람의 걸음을 G1에 옮기기

3회 · Google Colab CPU · Python 기초와 NumPy 배열 인덱싱

**[학생용 Student_Kit.zip 받기](https://github.com/helperlab/mbio_motion_gen_ai/raw/refs/heads/main/downloads/Student_Kit.zip)** · [개별 파일](downloads/) · [모델 입출력 참고표](docs/01_contract.md)

공개 보행 데이터를 인체 골격으로 재생한 뒤 SONIC으로 G1을 제어하고 동작의 정확도를 평가합니다. 아래 세 노트북은 학생용 ZIP에 모두 들어 있습니다.

## 차시별 실습

| 수업 | 직접 구현할 내용 | 수업을 마칠 때 확인할 결과 |
|---|---|---|
| [Day1](course/notebooks/Day1_Human_Encoder.ipynb) · 인체 데이터 | 1A~1E 이동 분석, 자세 투영, 원자료 보정, 회전 순서, 시간축 | 인체 영상, 좌표 비교 그래프, processed_motion.npz |
| [Day2](course/notebooks/Day2_G1_Closed_Loop.ipynb) · SONIC 제어 | 2A~2E Encoder 입력, 관측, Decoder 입력, 목표각, PD 토크 | 토큰 히트맵, 사람과 G1 비교 영상, baseline.npz |
| [Day3](course/notebooks/Day3_Ablation.ipynb) · 성능 평가 | 3A~3D RMSE, 명령 변화량, 팔 마스킹, 점수 | 오류 4종 진단, 결과표, report.md |

## Google Drive에서 시작하기

**2026.12.17 배포판** · 개인 Google 계정과 인터넷 연결을 준비하세요. GitHub 토큰은 필요하지 않습니다. 모든 로봇 제어는 시뮬레이션 안에서만 진행합니다.

1. 학생용 `Student_Kit.zip`을 컴퓨터에서 한 번만 풉니다. 안쪽의 **`course.zip`은 압축을 풀지 마세요.** 파일을 이미 공유받았다면 공통 ZIP과 학생용 노트북 세 개를 개인 Drive에 복사해도 됩니다.
2. [내 드라이브](https://drive.google.com/drive/my-drive) 바로 아래에 **`mbio_motion_gen_ai`** 폴더를 만듭니다. 기존 수업 폴더가 있다면 이름을 변경하고 작성한 노트북은 별도로 보관하세요. 같은 이름의 폴더를 두 개 만들지 마세요.
3. 이 폴더에 `course.zip`과 `notebooks/student` 안의 노트북 세 개를 올립니다. **공통 ZIP의 위치**가 중요합니다. 노트북은 하위 폴더에서 열어도 됩니다.

```text
내 드라이브/
└── mbio_motion_gen_ai/
    ├── course.zip
    ├── Day1_Human_Encoder.ipynb
    ├── Day2_G1_Closed_Loop.ipynb
    └── Day3_Ablation.ipynb
```

4. [Google Colab](https://colab.research.google.com/)에서 **파일 → 노트 열기 → Google Drive**로 이동해 Day1을 엽니다. Python 3 CPU 런타임을 사용합니다.
5. 첫 코드 셀을 실행하고 파일을 올린 계정의 Drive 연결을 승인하세요. 미리보기 영상이 나오면 두 번째 셀을 실행합니다. 최초 실행 시 GitHub와 Hugging Face에서 약 125 MB를 받아 `mbio_motion_gen_ai/cache`에 저장합니다.
6. 처음에는 `Group1_P34_original`과 4초를 선택합니다. 위에서부터 순서대로 실행하고 TODO의 `raise NotImplementedError(...)` 줄을 작성한 코드로 교체하세요. 함수 셀과 바로 아래 검사 셀을 실행해 ✓ 표시를 확인합니다. 빈칸이 남아 있으면 전체 실행이 중단됩니다.
7. 다음 차시에는 같은 계정으로 해당 노트북을 열고 첫 셀부터 실행합니다. `resume`을 선택하면 이전 모션과 길이를 불러옵니다. 구간을 바꾸려면 모션 이름을 직접 선택하세요.

### 다음 차시로 이어가기

1. **사람의 움직임을 어떻게 기록할까요?** Group1에서 40 Hz의 41개 자세가 왜 1초인지 설명하세요. 원자료 보정은 한 주기 중 처음 30프레임으로 연습합니다. 마지막 좌표 비교에서는 전체 시퀀스를 50 Hz로 저장합니다. 선택 길이는 영상과 제어에 사용할 구간입니다.
2. **로봇은 어떤 명령을 받을까요?** `resume`으로 선택을 복원합니다. 전날 파일이 없거나 다른 조건이면 원본에서 준비합니다. 토큰 변화가 큰 시각을 인체 영상에서 찾고, G1 무릎의 목표각과 실제각이 다른 구간을 확인하세요. 2F와 두 사람 비교는 선택 부록입니다.
3. **끝까지 걸으면 정확한 걸까요?** 전날의 궤적을 재현한 뒤 공식 걷기에서 오류 A~D를 진단합니다. Group에는 기준 G1 관절각이 없어 균형은 선택 보행으로, 관절 오차와 점수는 공식 `walk`로 평가합니다. `selected_stability.csv`의 selected_motion과 `results.csv`의 scored_motion을 확인하세요. 조별 과제는 3E 또는 3F 안내를 따릅니다. 조별 실험을 생략하면 미니 보고서로 이동합니다. 3G와 3H는 선택 부록입니다.

수업마다 퀴즈 다섯 문항과 수치를 담은 고찰을 작성합니다. 마지막 저장 셀에서 **저장 완료**를 확인하세요. `reflection.json`과 산출물은 `mbio_motion_gen_ai/outputs/선택이름/day1~day3`에 저장합니다. 같은 조건으로 재실행하면 파일을 갱신하므로 비교할 결과는 별도로 복사하세요. 첫 셀에는 신뢰할 수 있는 수업 ZIP만 사용하세요. 모든 제어는 시뮬레이션 전용입니다.

### 문제가 생기면

- course.zip을 못 찾으면 `내 드라이브/mbio_motion_gen_ai/course.zip`의 대소문자와 하위 폴더 중복을 확인합니다.
- 다운로드가 끊기면 두 번째 셀을 재실행합니다. 체크섬 오류가 있으면 메시지에 표시된 캐시 파일만 지우고 다시 받습니다.
- 렌더러가 느리면 2초로 줄입니다. OpenGL 초기화 오류가 남으면 런타임을 다시 시작하고 첫 셀부터 실행합니다. 렌더러 생성에 실패하면 골격 선화로 표시합니다.
- kick 항목이 안 열리면 Group 또는 walk를 선택합니다. 선택 목록은 개인 자료가 있을 때 사용할 항목도 보여 줍니다.

## 출처와 데이터 선택

**보행 6개** · Van Criekinge et al. (2023), [A full-body motion capture gait dataset of 138 able-bodied adults across the life span and 50 stroke survivors](https://doi.org/10.1038/s41597-023-02767-y). [전체 컬렉션](https://doi.org/10.6084/m9.figshare.c.6503791.v1) 중 [뇌졸중 생존자 50명 MAT](https://doi.org/10.6084/m9.figshare.24192507.v1)에서 유래한 SkeletonMuscle용 40 Hz 파생본입니다. Group 표기는 로컬 구분입니다. 모델은 Guoping Zhao의 Hamner2010 기반 SkeletonMuscle XML을 사용합니다.

[Figshare 파일 정보](https://api.figshare.com/v2/articles/24192507)의 파일 42450087과 로컬 MAT_normalizedData_PostStrokeAdults_v27-02-23.mat의 MD5는 모두 b866f174a3e7cd17aa5652f5383a5d4c입니다. 원 MAT의 표기는 CC0입니다. 각 NPZ의 왼쪽 무릎각 앞 30프레임을 부호 반전·도 변환해 PsideSegm_PsideData/KneeAngles/x의 1001점 파형과 비교했습니다. P_ICstop과 P_ICstart 차이를 100으로 나눈 보행 주기에 맞춰 선형 보간했습니다. P31은 세 번째 주기, 나머지는 첫 번째 주기에서 최대 절대 오차가 0.000005° 미만입니다. 수치는 course.zip의 data/origin.csv에 있습니다. 전체 시퀀스의 변환 이력이나 모든 관절을 대조한 결과로 확대 해석하지 마세요.

**1C 실습 자료** · `data/gait_source.npz`에는 공개 MAT에서 발췌한 Group별 한 주기의 골반 PELO.x·y와 Pside의 HipAngles.x, KneeAngles.x, AnkleAngles.x, KneeAngles.y가 순서대로 들어 있습니다. 각 파형은 1,001개 지점으로 이루어지며 원본 단위는 mm와 도입니다. 주기 번호는 1부터 셉니다. 수강생은 별도 다운로드가 필요 없습니다.

1C에서는 이 여섯 채널을 40 Hz의 첫 30프레임에 맞춰 변환합니다. 이어서 원래 NPZ의 40열을 모델의 38열에 배치하는 두 방법을 비교합니다. 결과는 `gait_conversion.png`와 `gait_mapping.csv`에 저장됩니다. Group 외의 모션을 선택한 경우 1C는 Group1으로 연습합니다.

**공식 걷기** · [GEAR-SONIC 샘플](https://huggingface.co/nvidia/GEAR-SONIC/tree/6733128a3d8a523b1418b06bca3cdf61c8b0987f/sample_data)의 walk_forward_amateur_001__A001과 좌우 반전본입니다. [공식 모델](https://huggingface.co/nvidia/GEAR-SONIC)과 [G1 실행 코드](https://github.com/NVlabs/GR00T-WholeBodyControl)는 고정 리비전에서 자동으로 받습니다.

**개인용 추가 모션** · [BONES-SEED](https://huggingface.co/datasets/bones-studio/seed)에서 선택한 kick_trash 계열 6쌍은 개인용 bones_private.zip이 있을 때만 활성화됩니다. 사용 권한이 있는 본인의 Drive에서 course.zip 옆에 두세요. 원본을 수강생에게 재배포하지 마세요. [이용 조건](https://huggingface.co/datasets/bones-studio/seed/blob/main/LICENSE.md)을 확인하세요. SMPL은 50 Hz, G1 CSV는 120 Hz로 처리했습니다. 루트 위치는 cm, 회전은 xyz 순서의 도 단위로 해석하며 동명 파일 시작점을 맞춥니다. 공식 샘플과 달리 이 추가 자료의 좌표 규약과 시간 동기화는 독립 기준으로 모두 검증되지 않았습니다.

Training data includes [Motion Data by Bones Studio](https://bones.studio/). Use of the underlying dataset is subject to the BONES Motion Capture Dataset License Agreement.
