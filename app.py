import cv2
import mediapipe as mp
import mediapipe.python.solutions.hands as mp_hands
import mediapipe.python.solutions.drawing_utils as mp_draw
import math
import time

class JutsuDetector:
    def __init__(self):
        self.mp_hands = mp_hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        self.mp_draw = mp_draw

    def calculate_distance(self, p1, p2):
        # Distância Euclidiana entre dois pontos
        return math.sqrt((p2.x - p1.x)**2 + (p2.y - p1.y)**2)

    def detect_kagemane(self, landmarks_list):
        # O jutsu exige as duas mãos na tela
        if len(landmarks_list) < 2:
            return False

        hand1 = landmarks_list[0].landmark
        hand2 = landmarks_list[1].landmark

        # Checar se as mãos estão unidas pela base (ponto 0)
        dist_bases = self.calculate_distance(hand1[0], hand2[0])
        if dist_bases > 0.15: # Limiar de distância tolerável
            return False

        # Verifica a lógica dos dedos esticados e dobrados para o Selo do Rato
        # Como não sabemos qual é a mão esquerda ou direita no array, testamos a regra
        # de forma genérica para as mãos juntas.
        def has_rat_seal(hand):
            index_up = hand[8].y < hand[6].y
            middle_up = hand[12].y < hand[10].y
            ring_down = hand[16].y > hand[14].y
            pinky_down = hand[20].y > hand[18].y
            return index_up and middle_up and ring_down and pinky_down

        # Se pelo menos uma das mãos estiver fazendo o formato correto e as bases estiverem juntas
        if has_rat_seal(hand1) or has_rat_seal(hand2):
            return True

        return False

def main():
    # Inicializa a webcam (0 é a câmera padrão)
    cap = cv2.VideoCapture(0)
    detector = JutsuDetector()
    p_time = 0

    while True:
        success, img = cap.read()
        if not success:
            print("Não foi possível acessar a webcam.")
            break

        # Espelha a imagem para não ficar invertido como na câmera frontal
        img = cv2.flip(img, 1)
        
        # O MediaPipe processa imagens em RGB, mas o OpenCV usa BGR
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = detector.hands.process(img_rgb)

        jutsu_ativo = False

        if results.multi_hand_landmarks:
            for hand_lms in results.multi_hand_landmarks:
                # Desenha os pontos e conexões na tela
                detector.mp_draw.draw_landmarks(img, hand_lms, detector.mp_hands.HAND_CONNECTIONS)
            
            # Passa a lista de mãos detectadas para a nossa regra de negócio
            jutsu_ativo = detector.detect_kagemane(results.multi_hand_landmarks)

        # Cálculo de FPS exigido pelo professor
        c_time = time.time()
        fps = 1 / (c_time - p_time) if (c_time - p_time) > 0 else 0
        p_time = c_time

        # Exibe as informações na tela
        cv2.putText(img, f'FPS: {int(fps)}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

        if jutsu_ativo:
            cv2.putText(img, 'KAGEMANE NO JUTSU!', (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 4)

        # Renderiza a janela
        cv2.imshow("Tarefa 4 - PDI", img)

        # Pressione 'q' para sair do loop e fechar a câmera
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()