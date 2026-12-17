# Google Drive 실행 안내

[학생용 ZIP과 차시별 실습](../README.md)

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
6. ② **실습할 모션 선택** 셀을 실행하고 드롭다운에서 `Group1_P34_original`을 고릅니다. ③ **선택한 모션 불러오기** 셀에서 재생 길이를 4초로 설정하고 실행합니다. 위에서부터 순서대로 실행하고 TODO의 `raise NotImplementedError(...)` 줄을 작성한 코드로 교체하세요. 함수 셀과 바로 아래 검사 셀을 실행해 ✓ 표시를 확인합니다. 빈칸이 남아 있으면 전체 실행이 중단됩니다.
7. 다음 차시에는 같은 계정으로 해당 노트북을 열고 첫 셀부터 실행합니다. `resume`을 선택하면 이전 모션과 길이를 불러옵니다. 구간을 바꾸려면 모션 이름을 직접 선택하세요.

## 선택 실습

[동작 준비 및 이용 조건](../README.md#선택-실습--bones-seed에서-동작-고르기)을 확인하세요. 개인 Drive의 `mbio_motion_gen_ai/custom_motions/`에 SOMA BVH와 선택 사항인 동명 G1 CSV를 두고 ②를 실행하고 드롭다운에서 파일을 고른 뒤 ③을 실행하세요. 추가 파일 없이도 기본 과정 전체를 진행할 수 있습니다.
