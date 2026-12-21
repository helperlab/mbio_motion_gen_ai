# SONIC으로 사람의 걸음을 G1에 옮기기

3회 · Google Colab CPU · Python 기초와 NumPy 배열 인덱싱

**[학생용 Student_Kit.zip 받기](https://github.com/helperlab/mbio_motion_gen_ai/raw/refs/heads/main/downloads/Student_Kit.zip)** · [개별 파일](downloads/) · [모델 입출력 참고표](docs/01_contract.md)

공개 보행 데이터를 인체 골격으로 재생한 뒤 SONIC으로 G1을 제어하고 동작의 정확도를 평가합니다. 아래 세 노트북은 학생용 ZIP에 모두 들어 있습니다.

## 차시별 실습

| 수업 | 직접 구현할 내용 | 수업을 마칠 때 확인할 결과 |
|---|---|---|
| [Day1](course/notebooks/Day1_Human_Encoder.ipynb) · 인체 데이터 | 1A~1E 이동 분석, 자세 투영, 원자료 보정, 회전 순서, 시간축 | 인체 영상, 좌표 비교 그래프, processed_motion.npz |
| [Day2](course/notebooks/Day2_G1_Closed_Loop.ipynb) · SONIC 제어 | 2A~2E Encoder 입력, 관측, Decoder 입력, 목표각, PD 토크 | 토큰 히트맵, 사람과 G1 비교 영상, baseline.npz |
| [Day3](course/notebooks/Day3_Ablation.ipynb) · 성능 평가 | 3A~3D RMSE, 명령 변화량, 팔 마스킹, 점수 | 오류 4종 진단, 결과표, 비교 영상 |

## Google Drive에서 시작하기

**2026.12.17 추가 동작 지원판** · 개인 Google 계정과 인터넷 연결을 준비하세요. GitHub 토큰은 필요하지 않습니다. 모든 로봇 제어는 시뮬레이션 안에서만 진행합니다.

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
6. ② **실습할 모션 선택** 셀을 실행하고 드롭다운에서 `Group1_P34_original`을 고릅니다. ③ **선택한 모션 불러오기** 셀에서 재생 길이를 4초로 설정하고 실행합니다. 위에서부터 순서대로 실행합니다. 직접 작성할 때는 `def` 아래의 TODO와 `raise NotImplementedError(...)`를 함수 본문으로 교체하세요. 도움이 필요하면 **AI 질문 예시 보기 (선택)** 옆 화살표를 눌러 상자 안의 글만 복사하세요. AI가 완성한 함수를 붙여 넣을 때는 기존 `def` 줄까지 포함해 교체합니다. 함수 셀과 바로 아래 검사 셀을 실행해 ✓ 표시를 확인합니다. 빈칸이 남아 있으면 전체 실행이 중단됩니다.
7. 다음 차시에는 같은 계정으로 해당 노트북을 열고 첫 셀부터 실행합니다. `resume`을 선택하면 이전 모션과 길이를 불러옵니다. 구간을 바꾸려면 모션 이름을 직접 선택하세요.

### 다음 차시로 이어가기

1. **사람의 움직임을 어떻게 기록할까요?** Group1에서 40 Hz의 41개 자세가 왜 1초인지 설명하세요. 원자료 보정은 한 주기 중 처음 30프레임으로 연습합니다. 마지막 좌표 비교에서는 전체 시퀀스를 50 Hz로 저장합니다. 선택 길이는 영상과 제어에 사용할 구간입니다.
2. **로봇은 어떤 명령을 받을까요?** `resume`으로 선택을 복원합니다. 전날 파일이 없거나 다른 조건이면 원본에서 준비합니다. 토큰 변화가 큰 시각을 인체 영상에서 찾고, G1 무릎의 목표각과 실제각이 다른 구간을 확인하세요. 2F와 두 사람 비교는 선택 부록입니다.
3. **끝까지 걸으면 정확한 걸까요?** 전날의 궤적을 재현한 뒤 공식 걷기에서 오류 A~D를 진단합니다. Group과 BVH 단독에는 기준 G1 관절각이 없어 균형은 선택 보행으로, 관절 오차와 점수는 공식 `walk`로 평가합니다. `selected_stability.csv`의 selected_motion과 `results.csv`의 scored_motion을 확인하세요. 조별 과제는 3E 또는 3F 안내를 따릅니다. 조별 실험을 생략하면 결과 비교로 이동합니다. 3G와 3H는 선택 부록입니다.

각 차시는 다섯 문항의 퀴즈로 마칩니다. A 또는 B 다섯 글자를 입력하고 실행하면 결과가 저장됩니다. 서술형 과제나 제출물은 없습니다. `quiz.json`과 산출물은 `mbio_motion_gen_ai/outputs/선택이름/day1~day3`에 저장합니다. 같은 조건으로 재실행하면 파일을 갱신하므로 비교할 결과는 별도로 복사하세요. 첫 셀에는 신뢰할 수 있는 수업 ZIP만 사용하세요. 모든 제어는 시뮬레이션 전용입니다.

### 문제가 생기면

- course.zip을 못 찾으면 `내 드라이브/mbio_motion_gen_ai/course.zip`의 대소문자와 하위 폴더 중복을 확인합니다.
- 다운로드가 끊기면 두 번째 셀을 재실행합니다. 체크섬 오류가 있으면 메시지에 표시된 캐시 파일만 지우고 다시 받습니다.
- 렌더러가 느리면 2초로 줄입니다. OpenGL 초기화 오류가 남으면 런타임을 다시 시작하고 첫 셀부터 실행합니다. 렌더러 생성에 실패하면 골격 선화로 표시합니다.

## 선택 실습 · BONES-SEED에서 동작 고르기

**기본 과정은 추가 다운로드 없이 진행합니다.** 처음에는 Group1으로 실습하세요. 원하는 동작을 추가할 때는 아래 순서대로 준비한 뒤 ②부터 실행합니다. 이번 배포본의 노트북과 `course.zip`을 함께 사용하세요.

1. [동작 뷰어](https://seed-viewer.bones.studio/)에서 관심 있는 동작을 찾고 이름과 좌우 반전 표시를 확인하세요. 첫 실험은 서서 시작하는 짧은 동작을 권합니다.
2. [공식 이용 조건](https://bones.studio/info/seed-license)에서 소속 기관의 이용 자격과 목적, 비공개 저장 환경을 확인하세요. 학술기관·스타트업 요건 또는 별도 허가를 충족한 경우에만 [Hugging Face 공식 페이지](https://huggingface.co/datasets/bones-studio/seed)에 본인 계정으로 로그인하고 접근 조건에 동의하세요. 수강 등록만으로 권한이 생기지 않습니다. 불확실하면 기본 자료를 사용하세요.
3. 공식 저장소의 **Files**에서 SOMA Uniform 또는 Proportional 중 하나를 선택합니다. 압축 묶음으로 제공되면 컴퓨터에서 풀고 `soma_uniform/bvh/날짜/` 또는 `soma_proportional/bvh/날짜/`에서 원하는 **BVH 한 개**를 찾습니다. 메타데이터의 `move_soma_uniform_path`, `move_soma_proportional_path`도 참고하세요.
4. 관절 오차까지 평가하려면 `g1/csv/날짜/`에서 **같은 이름**의 CSV를 찾습니다. 메타데이터의 `move_g1_mujoco_path`와 대조하세요. 파일명 끝의 `_M`도 같아야 합니다. 두 파일을 아래처럼 같은 개인 폴더에 올리세요. 예시 이름 대신 원래 파일명을 유지합니다.

```text
내 드라이브/mbio_motion_gen_ai/
├── course.zip
└── custom_motions/
    └── practice/
        ├── example.bvh
        └── example.csv
```

|준비한 자료|실습 범위|
|---|---|
|SOMA BVH 한 개|인체 재생, G1 제어, 균형 비교. 관절 오차와 종합점수 실습은 공식 walk 사용|
|SOMA BVH + 동명 G1 CSV|위 실습과 선택 동작의 참조 오차, Mode 0 비교, 입력 변형 평가|
|CSV만 있거나 파일 형식 오류|②에 원인을 표시하고 해당 동작을 목록에서 제외|

선택한 파일 몇 개만 올리세요. 두 파일의 이름이 다르면 BVH 단독으로 처리하며 짝이 없는 CSV는 경고가 표시됩니다. 잘못된 CSV가 있으면 이름과 길이를 확인하거나 CSV를 폴더 밖으로 옮겨 BVH만 사용하세요. 폴더 안의 모든 BVH를 읽습니다. 조별 공유 폴더, 공개 저장소, AI 대화에 원본이나 변환 배열을 올리지 마세요. 결과를 공유할 때는 허용된 요약 수치만 사용하세요.

**변환 범위**  SOMA 전용 계층과 cm 단위, Y축 위쪽을 가정합니다. 1초 이상인 BVH가 필요합니다. CSV를 함께 쓸 때 두 자료는 120 Hz이고 프레임 수가 같아야 합니다. CSV 루트는 cm와 xyz 순서의 도로 해석합니다. 첫 프레임을 맞춘 뒤 같은 시각끼리 비교합니다. 같은 이름과 길이만으로 동기화나 좌표계가 보장되지는 않으므로 영상을 확인하세요.

**세 차시 연결**  ②의 드롭다운에서 모션을 고른 뒤 ③을 실행하세요. 다음 차시에는 ②에서 `resume`을 선택하면 같은 모션과 길이를 불러옵니다. 파일 이름, 위치, 내용이 달라지면 다른 동작으로 인식합니다.

- 1일차 1F에서 24관절 대응표와 50 Hz 변환 결과를 확인합니다.
- 2일차에는 같은 파일을 불러와 공식 보행과 함께 G1 영상으로 재현합니다.
- 3일차에는 `custom_vs_walk.csv`에서 완주율과 최저 골반 높이를 비교합니다. G1 참조가 없으면 개인 동작의 RMSE는 비워 두고 후속 점수 실험은 공식 걷기로 진행합니다.

## 출처와 데이터 선택

**보행 6개** · Van Criekinge et al. (2023), [A full-body motion capture gait dataset of 138 able-bodied adults across the life span and 50 stroke survivors](https://doi.org/10.1038/s41597-023-02767-y). [전체 컬렉션](https://doi.org/10.6084/m9.figshare.c.6503791.v1) 중 [뇌졸중 생존자 50명 MAT](https://doi.org/10.6084/m9.figshare.24192507.v1)에서 유래한 SkeletonMuscle용 40 Hz 파생본입니다. Group 표기는 로컬 구분입니다. 모델은 Guoping Zhao의 Hamner2010 기반 SkeletonMuscle XML을 사용합니다.

[Figshare 파일 정보](https://api.figshare.com/v2/articles/24192507)의 파일 42450087과 로컬 MAT_normalizedData_PostStrokeAdults_v27-02-23.mat의 MD5는 모두 b866f174a3e7cd17aa5652f5383a5d4c입니다. 원 MAT의 표기는 CC0입니다. 각 NPZ의 왼쪽 무릎각 앞 30프레임을 부호 반전·도 변환해 PsideSegm_PsideData/KneeAngles/x의 1001점 파형과 비교했습니다. P_ICstop과 P_ICstart 차이를 100으로 나눈 보행 주기에 맞춰 선형 보간했습니다. P31은 세 번째 주기, 나머지는 첫 번째 주기에서 최대 절대 오차가 0.000005° 미만입니다. 수치는 course.zip의 data/origin.csv에 있습니다. 전체 시퀀스의 변환 이력이나 모든 관절을 대조한 결과로 확대 해석하지 마세요.

**1C 실습 자료** · `data/gait_source.npz`에는 공개 MAT에서 발췌한 Group별 한 주기의 골반 PELO.x·y와 Pside의 HipAngles.x, KneeAngles.x, AnkleAngles.x, KneeAngles.y가 순서대로 들어 있습니다. 각 파형은 1,001개 지점으로 이루어지며 원본 단위는 mm와 도입니다. 주기 번호는 1부터 셉니다. 수강생은 별도 다운로드가 필요 없습니다.

1C에서는 이 여섯 채널을 40 Hz의 첫 30프레임에 맞춰 변환합니다. 이어서 원래 NPZ의 40열을 모델의 38열에 배치하는 두 방법을 비교합니다. 결과는 `gait_conversion.png`와 `gait_mapping.csv`에 저장됩니다. Group 외의 모션을 선택한 경우 1C는 Group1으로 연습합니다.

**공식 걷기** · [GEAR-SONIC 샘플](https://huggingface.co/nvidia/GEAR-SONIC/tree/6733128a3d8a523b1418b06bca3cdf61c8b0987f/sample_data)의 walk_forward_amateur_001__A001과 좌우 반전본입니다. [공식 모델](https://huggingface.co/nvidia/GEAR-SONIC)과 [G1 실행 코드](https://github.com/NVlabs/GR00T-WholeBodyControl)는 고정 리비전에서 자동으로 받습니다.


Training data includes [Motion Data by Bones Studio](https://bones.studio/). Use of the underlying dataset is subject to the BONES Motion Capture Dataset License Agreement.
