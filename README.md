# Rock Paper Scissors with MediaPipe

MediaPipe 손 인식을 활용한 가위바위보 게임입니다. 웹캠으로 손 제스처를 인식하여 컴퓨터와 가위바위보 대결을 합니다.

## 설치

```bash
pip install -r requirements.txt
```

## 실행

```bash
python rock_paper_scissors.py
```

## 조작법

| 키 | 동작 |
|---|---|
| `SPACE` | 게임 시작 (3초 카운트다운 후 판정) |
| `R` | 점수 리셋 |
| `Q` | 게임 종료 |

## 손 제스처

| 제스처 | 동작 |
|---|---|
| 바위 (Rock) | 주먹을 쥐기 |
| 보 (Paper) | 손을 펴기 |
| 가위 (Scissors) | 검지와 중지만 펴기 |

## 기술 스택

- Python 3.8+
- MediaPipe (손 인식)
- OpenCV (웹캠 처리 및 UI)
- NumPy
