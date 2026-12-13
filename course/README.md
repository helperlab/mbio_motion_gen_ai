# 사람의 걸음을 G1 로봇으로 옮기기

**[파일로 받기 · Student_Kit.zip 및 개별 노트북](../downloads/)** — 개인 Drive에 올려서 실행하는 버전입니다. Colab에 GitHub 토큰을 등록할 필요가 없습니다.

**3일 × 120분 · Google Colab CPU · 개인 PC에 설치할 프로그램 없음**

Google 계정과 이 저장소에 초대받은 GitHub 계정을 준비하세요. 각 노트북의 첫 셀이 공통 코드, 인체 모델과 보행 자료를 가져옵니다. 별도 자료 다운로드나 Drive 폴더 생성은 필요 없습니다.

| 차시 | Colab에서 열기 | 직접 완성할 내용 | 결과 |
|---|---|---|---|
| 1일차 | [인체 모션과 Encoder](https://colab.research.google.com/github/helperlab/mbio_motion_gen_ai/blob/main/course/notebooks/Day1_Human_Encoder.ipynb) | 자세 투영, 쿼터니언, 시간 정렬, 1,762차원 입력 | 인체 영상과 토큰 히트맵 |
| 2일차 | [G1 폐루프 제어](https://colab.research.google.com/github/helperlab/mbio_motion_gen_ai/blob/main/course/notebooks/Day2_G1_Closed_Loop.ipynb) | 관절 관측, 994차원 입력, 목표각, PD 토크 | 사람과 로봇 비교 영상, 오류 4종 |
| 3일차 | [입력 변화와 성능 평가](https://colab.research.google.com/github/helperlab/mbio_motion_gen_ai/blob/main/course/notebooks/Day3_Ablation.ipynb) | 부위별 오차, 팔 마스킹, 종합 점수 | 6가지 조건 비교표와 보고서 |

## 처음 한 번 준비하기

1. GitHub에서 수업 초대를 수락하고 [노트북 목록](notebooks/)이 보이는지 확인합니다.
2. [Colab의 GitHub 탭](https://colab.research.google.com/github)에서 같은 GitHub 계정을 연결합니다. 비공개 저장소 포함(Include private repos)을 켜고 요청된 접근을 승인합니다.
3. [GitHub 토큰 설정](https://github.com/settings/personal-access-tokens/new)에서 본인의 Fine-grained token을 발급합니다. 소유자는 **helperlab**, 저장소는 **Only select repositories → mbio_motion_gen_ai**, Repository permissions는 **Contents → Read-only**로 정합니다. 만료일은 수업 종료 이후로 선택합니다. 조직의 승인이 필요한 경우 승인된 뒤 사용할 수 있습니다.
4. 위의 1일차 링크를 열고 **파일 → Drive에 사본 저장**을 선택합니다. 개인 사본의 왼쪽 열쇠 아이콘(보안 비밀)에서 이름을 `SONIC_GITHUB_TOKEN`으로 지정하고 값에 본인 토큰을 저장합니다. 이 사본에 노트북 액세스를 켭니다. 2·3일차 사본에서도 같은 비밀의 접근을 각각 켜세요.

**토큰은 노트북 코드나 AI 대화에 붙여 넣지 마세요.** 교육생끼리 토큰을 공유하지 않습니다. 조직 외부 협업자는 토큰 생성 화면에서 조직이 보이지 않을 수 있습니다. 이 경우 강사에게 조직 멤버 자격과 해당 저장소 읽기 권한을 확인받으세요. [GitHub 권한 안내](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)

## 매 수업 시작하기

- 런타임 유형을 Python 3, CPU로 두고 첫 셀부터 차례로 실행합니다. 최초 실행 시 GitHub와 Hugging Face 접속이 필요합니다.
- 기본값에서는 현재 런타임에 결과를 저장합니다. 다른 날에도 결과와 선택을 유지하려면 각 노트북 첫 셀에서 **SAVE_TO_DRIVE**를 켜고 Google Drive 연결을 승인하세요. 영상과 표는 내 드라이브의 `SONIC/outputs`에 저장됩니다. 같은 모션과 차시로 재실행하면 이전 결과가 갱신됩니다.
- 첫 모션은 `Group1_P34_original`과 4초를 추천합니다. `resume`은 저장된 선택을 사용합니다. Drive를 연결하지 않으면 다음 런타임에서 모션을 다시 지정하세요.
- TODO에 있는 예외 발생 줄만 바꿉니다. 바로 아래 검사 셀의 ✓ 표시를 확인하고 넘어갑니다. 빈칸이 남은 상태에서 전체 실행을 누르면 첫 과제에서 멈춥니다.
- [입출력과 좌표계 참고 자료](../docs/01_contract.md) · [SONIC 연구 소개](https://nvlabs.github.io/SONIC/) · [공식 모델](https://huggingface.co/nvidia/GEAR-SONIC)

## 문제가 생기면

| 증상 | 확인할 내용 |
|---|---|
| 노트북 링크가 열리지 않음 | 초대를 받은 계정과 Colab에 연결한 GitHub 계정이 같은지 확인하고 비공개 저장소 포함을 켭니다. |
| 첫 셀에서 자료 가져오기 실패 | 비밀 이름, 노트북 액세스, 토큰 만료 및 조직 승인을 확인합니다. 브라우저에서 노트북을 여는 권한과 런타임에서 GitHub 자료를 읽는 권한이 각각 필요합니다. |
| Drive 승인 실패 | SAVE_TO_DRIVE를 끄고 다시 실행합니다. 종료 전 필요한 파일을 Colab의 파일 탭에서 내려받으세요. |
| 렌더링이 오래 걸림 | 2초로 줄여 확인합니다. 런타임 재시작 후에는 처음부터 다시 실행합니다. |
## 출처와 데이터 선택

**보행 6개** · Van Criekinge et al. (2023), [A full-body motion capture gait dataset of 138 able-bodied adults across the life span and 50 stroke survivors](https://doi.org/10.1038/s41597-023-02767-y). [전체 컬렉션](https://doi.org/10.6084/m9.figshare.c.6503791.v1) 중 [뇌졸중 생존자 50명 MAT](https://doi.org/10.6084/m9.figshare.24192507.v1)에서 유래한 SkeletonMuscle용 40 Hz 파생본입니다. Group 표기는 로컬 구분입니다. 모델은 Guoping Zhao의 Hamner2010 기반 SkeletonMuscle XML을 사용합니다.

[Figshare 파일 정보](https://api.figshare.com/v2/articles/24192507)의 파일 42450087과 로컬 MAT_normalizedData_PostStrokeAdults_v27-02-23.mat의 MD5는 모두 b866f174a3e7cd17aa5652f5383a5d4c입니다. 원 MAT의 표기는 CC0입니다. 각 NPZ의 왼쪽 무릎각 앞 30프레임을 부호 반전·도 변환해 PsideSegm_PsideData/KneeAngles/x의 1001점 파형과 비교했습니다. P_ICstop과 P_ICstart 차이를 100으로 나눈 보행 주기에 맞춰 선형 보간했습니다. P31은 세 번째 주기, 나머지는 첫 번째 주기에서 최대 절대 오차가 0.000005° 미만입니다. 수치는 [data/origin.csv](data/origin.csv)에 있습니다. 전체 시퀀스의 변환 이력이나 모든 관절을 대조한 결과로 확대 해석하지 마세요.

**공식 걷기** · [GEAR-SONIC 샘플](https://huggingface.co/nvidia/GEAR-SONIC/tree/6733128a3d8a523b1418b06bca3cdf61c8b0987f/sample_data)의 walk_forward_amateur_001__A001과 좌우 반전본입니다. [공식 모델](https://huggingface.co/nvidia/GEAR-SONIC)과 [G1 실행 코드](https://github.com/NVlabs/GR00T-WholeBodyControl)는 고정 리비전에서 자동으로 받습니다.

Training data includes [Motion Data by Bones Studio](https://bones.studio/). Use of the underlying dataset is subject to the BONES Motion Capture Dataset License Agreement.
