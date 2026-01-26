"""
MediaPipe를 이용한 가위바위보 게임
웹캠으로 손 제스처를 인식하여 컴퓨터와 가위바위보 대결을 합니다.

조작법:
- SPACE: 게임 시작 (3초 카운트다운 후 판정)
- Q: 게임 종료
- R: 점수 리셋
"""

import cv2
import mediapipe as mp
import random
import time

# MediaPipe 초기화
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

# 손가락 랜드마크 인덱스
THUMB_TIP = 4
THUMB_MCP = 2
INDEX_TIP = 8
INDEX_PIP = 6
MIDDLE_TIP = 12
MIDDLE_PIP = 10
RING_TIP = 16
RING_PIP = 14
PINKY_TIP = 20
PINKY_PIP = 18
WRIST = 0


def count_fingers(hand_landmarks, handedness):
    """손가락이 펴진 개수를 세고 어떤 손가락이 펴졌는지 반환"""
    fingers = []
    landmarks = hand_landmarks.landmark

    # 손의 방향 확인 (왼손/오른손)
    is_right_hand = handedness.classification[0].label == "Right"

    # 엄지: 손의 방향에 따라 다르게 판단
    if is_right_hand:
        if landmarks[THUMB_TIP].x < landmarks[THUMB_MCP].x:
            fingers.append(1)
        else:
            fingers.append(0)
    else:
        if landmarks[THUMB_TIP].x > landmarks[THUMB_MCP].x:
            fingers.append(1)
        else:
            fingers.append(0)

    # 검지 ~ 새끼손가락: TIP이 PIP보다 위에 있으면 펴진 것
    finger_tips = [INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP]
    finger_pips = [INDEX_PIP, MIDDLE_PIP, RING_PIP, PINKY_PIP]

    for tip, pip in zip(finger_tips, finger_pips):
        if landmarks[tip].y < landmarks[pip].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers


def recognize_gesture(fingers):
    """손가락 상태로 가위/바위/보 판별"""
    finger_count = sum(fingers)

    # 바위: 모든 손가락이 접힘 (0-1개)
    if finger_count <= 1:
        return "rock", "바위"

    # 보: 모든 손가락이 펴짐 (4-5개)
    if finger_count >= 4:
        return "paper", "보"

    # 가위: 검지와 중지만 펴짐
    # fingers = [엄지, 검지, 중지, 약지, 새끼]
    if fingers[1] == 1 and fingers[2] == 1:
        if fingers[3] == 0 and fingers[4] == 0:
            return "scissors", "가위"

    # 그 외의 경우
    return "unknown", "인식 불가"


def get_computer_choice():
    """컴퓨터의 랜덤 선택"""
    choices = [("rock", "바위"), ("paper", "보"), ("scissors", "가위")]
    return random.choice(choices)


def determine_winner(player, computer):
    """승패 결정"""
    if player == computer:
        return "draw", "무승부!"

    wins = {
        "rock": "scissors",      # 바위는 가위를 이김
        "scissors": "paper",     # 가위는 보를 이김
        "paper": "rock"          # 보는 바위를 이김
    }

    if wins.get(player) == computer:
        return "win", "승리!"
    return "lose", "패배!"


def draw_text_korean(img, text, position, font_scale=1, color=(255, 255, 255), thickness=2):
    """텍스트 그리기 (한글 지원을 위해 영어로 대체 표시도 함께)"""
    cv2.putText(img, text, position, cv2.FONT_HERSHEY_SIMPLEX,
                font_scale, color, thickness, cv2.LINE_AA)


def main():
    # 웹캠 초기화
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    # 점수
    player_score = 0
    computer_score = 0

    # 게임 상태
    game_active = False
    countdown_start = 0
    countdown_duration = 3

    # 결과 표시
    result_text = ""
    result_color = (255, 255, 255)
    player_choice_text = ""
    computer_choice_text = ""

    # 제스처 이모지/심볼
    gesture_symbols = {
        "rock": "[ROCK]",
        "paper": "[PAPER]",
        "scissors": "[SCISSORS]",
        "unknown": "[?]"
    }

    with mp_hands.Hands(
        model_complexity=0,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.5,
        max_num_hands=1
    ) as hands:

        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                print("카메라를 찾을 수 없습니다.")
                break

            # 좌우 반전 (거울 모드)
            frame = cv2.flip(frame, 1)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # 손 인식
            results = hands.process(frame_rgb)

            current_gesture = "unknown"
            current_gesture_kr = ""

            # 손이 감지된 경우
            if results.multi_hand_landmarks:
                for hand_landmarks, handedness in zip(
                    results.multi_hand_landmarks,
                    results.multi_handedness
                ):
                    # 손 랜드마크 그리기
                    mp_drawing.draw_landmarks(
                        frame,
                        hand_landmarks,
                        mp_hands.HAND_CONNECTIONS,
                        mp_drawing_styles.get_default_hand_landmarks_style(),
                        mp_drawing_styles.get_default_hand_connections_style()
                    )

                    # 제스처 인식
                    fingers = count_fingers(hand_landmarks, handedness)
                    current_gesture, current_gesture_kr = recognize_gesture(fingers)

            # 카운트다운 처리
            if game_active:
                elapsed = time.time() - countdown_start
                remaining = countdown_duration - int(elapsed)

                if remaining > 0:
                    # 카운트다운 표시
                    cv2.putText(frame, str(remaining), (frame.shape[1]//2 - 50, frame.shape[0]//2),
                               cv2.FONT_HERSHEY_SIMPLEX, 5, (0, 255, 255), 10, cv2.LINE_AA)
                else:
                    # 게임 판정
                    game_active = False

                    if current_gesture != "unknown":
                        computer_choice, computer_choice_kr = get_computer_choice()
                        result, result_kr = determine_winner(current_gesture, computer_choice)

                        player_choice_text = f"You: {gesture_symbols[current_gesture]} ({current_gesture_kr})"
                        computer_choice_text = f"Computer: {gesture_symbols[computer_choice]} ({computer_choice_kr})"

                        if result == "win":
                            player_score += 1
                            result_text = "WIN!"
                            result_color = (0, 255, 0)
                        elif result == "lose":
                            computer_score += 1
                            result_text = "LOSE!"
                            result_color = (0, 0, 255)
                        else:
                            result_text = "DRAW!"
                            result_color = (255, 255, 0)
                    else:
                        result_text = "Hand not detected!"
                        result_color = (0, 165, 255)
                        player_choice_text = ""
                        computer_choice_text = ""

            # UI 그리기
            # 상단 정보
            cv2.rectangle(frame, (0, 0), (frame.shape[1], 80), (50, 50, 50), -1)
            cv2.putText(frame, "Rock Paper Scissors Game", (20, 35),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)
            cv2.putText(frame, f"Score - You: {player_score}  Computer: {computer_score}", (20, 65),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2, cv2.LINE_AA)

            # 현재 제스처 표시
            if current_gesture != "unknown" and not game_active:
                gesture_display = f"Your gesture: {gesture_symbols[current_gesture]}"
                cv2.putText(frame, gesture_display, (20, 130),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)

            # 결과 표시
            if result_text and not game_active:
                cv2.putText(frame, result_text, (frame.shape[1]//2 - 100, frame.shape[0]//2 - 50),
                           cv2.FONT_HERSHEY_SIMPLEX, 2, result_color, 4, cv2.LINE_AA)
                cv2.putText(frame, player_choice_text, (frame.shape[1]//2 - 150, frame.shape[0]//2 + 20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
                cv2.putText(frame, computer_choice_text, (frame.shape[1]//2 - 150, frame.shape[0]//2 + 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)

            # 하단 안내
            cv2.rectangle(frame, (0, frame.shape[0]-50), (frame.shape[1], frame.shape[0]), (50, 50, 50), -1)
            cv2.putText(frame, "SPACE: Start Game | R: Reset Score | Q: Quit",
                       (20, frame.shape[0]-15),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2, cv2.LINE_AA)

            # 화면 표시
            cv2.imshow('Rock Paper Scissors', frame)

            # 키 입력 처리
            key = cv2.waitKey(1) & 0xFF

            if key == ord('q'):
                break
            elif key == ord(' ') and not game_active:
                # 게임 시작
                game_active = True
                countdown_start = time.time()
                result_text = ""
                player_choice_text = ""
                computer_choice_text = ""
            elif key == ord('r'):
                # 점수 리셋
                player_score = 0
                computer_score = 0
                result_text = ""
                player_choice_text = ""
                computer_choice_text = ""

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    print("=" * 50)
    print("  Rock Paper Scissors with MediaPipe")
    print("=" * 50)
    print("\nControls:")
    print("  SPACE - Start game (3 second countdown)")
    print("  R     - Reset score")
    print("  Q     - Quit game")
    print("\nGestures:")
    print("  Rock     - Make a fist")
    print("  Paper    - Open hand")
    print("  Scissors - Index and middle finger up")
    print("\nStarting camera...")
    main()
