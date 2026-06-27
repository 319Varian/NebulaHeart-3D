# pyright: reportUndefinedVariable=false
import cv2
import mediapipe as mp
import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import math
import threading
import time

# ==========================================
# KONFIGURASI & INISIALISASI
# ==========================================
WIDTH, HEIGHT = 1280, 800
NUM_PARTICLES = 1500
CAMERA_WIDTH, CAMERA_HEIGHT = 320, 240

lock = threading.Lock()
shared_data = {
    "mode": 1,
    "target_x": 0.0,
    "target_y": 0.0,
    "target_z": -12.0,
    "frame": None,
    "running": True,
}


def build_particle_formations(num_particles):
    """Generator partikel unik karya Aii untuk membentuk ruang nebula, planet, teks, hati, dan aurora."""
    pos_space = np.random.uniform(-4.0, 4.0, (num_particles, 3))

    pos_planet = np.zeros((num_particles, 3))
    num_sphere = 700
    for i in range(num_sphere):
        phi = np.random.uniform(0, 2 * np.pi)
        costheta = np.random.uniform(-1, 1)
        theta = np.arccos(costheta)
        radius = 1.3
        pos_planet[i, 0] = radius * np.sin(theta) * np.cos(phi)
        pos_planet[i, 1] = radius * np.sin(theta) * np.sin(phi)
        pos_planet[i, 2] = radius * np.cos(theta)

    for i in range(num_sphere, num_particles):
        theta = np.random.uniform(0, 2 * np.pi)
        radius = np.random.uniform(1.8, 3.8)
        pos_planet[i, 0] = radius * np.cos(theta)
        pos_planet[i, 1] = np.random.uniform(-0.05, 0.05)
        pos_planet[i, 2] = radius * np.sin(theta)

    pos_text = create_text_particle_cloud(num_particles, "AII Sayang ADE")

    pos_heart = np.zeros((num_particles, 3))
    for i in range(num_particles):
        t = np.random.uniform(-np.pi, np.pi)
        p = np.random.uniform(-np.pi, np.pi)

        x = 2.0 * (np.sin(t) ** 3)
        y = 2.0 * np.cos(t) - 0.7 * np.cos(2 * t) - 0.3 * np.cos(3 * t) - 0.1 * np.cos(4 * t)
        z = np.sin(p) * 0.4

        pos_heart[i, 0] = x * 0.85
        pos_heart[i, 1] = (y * 0.85) + 0.5
        pos_heart[i, 2] = z

    pos_aurora = np.zeros((num_particles, 3))
    for i in range(num_particles):
        t = np.random.uniform(0.0, 4.0 * np.pi)
        radius = 0.7 + 0.35 * np.sin(t * 0.9)
        x = radius * np.cos(t)
        y = radius * np.sin(t) * 0.8
        z = 0.8 * np.sin(t * 1.7) + 0.2 * np.cos(t * 0.5)
        pos_aurora[i, 0] = x
        pos_aurora[i, 1] = y
        pos_aurora[i, 2] = z

    return pos_space, pos_planet, pos_text, pos_heart, pos_aurora


def create_text_particle_cloud(num_particles, text_label):
    """Membangun formasi partikel dari teks khusus agar terlihat jelas dalam ruang 3D."""
    text_image = np.zeros((220, 1000), dtype=np.uint8)
    cv2.putText(
        text_image,
        text_label,
        (20, 150),
        cv2.FONT_HERSHEY_SIMPLEX,
        2.2,
        255,
        7,
        cv2.LINE_AA,
    )
    y_indices, x_indices = np.where(text_image > 0)
    x_text = (x_indices - 500) / 95.0
    y_text = -(y_indices - 110) / 95.0
    z_text = np.random.uniform(-0.15, 0.15, len(x_text))
    text_points = np.stack((x_text, y_text, z_text), axis=-1)
    chosen_indices = np.random.choice(len(text_points), num_particles, replace=True)
    return text_points[chosen_indices]


pos_space, pos_planet, pos_text, pos_heart, pos_aurora = build_particle_formations(NUM_PARTICLES)
current_pos = np.copy(pos_space)
target_pos = np.copy(pos_space)

# ==========================================
# FUNGSI LOGIKA DETEKSI GESTUR
# ==========================================
def detect_gesture_mode(hand_landmarks):
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    finger_up = [hand_landmarks.landmark[t].y < hand_landmarks.landmark[p].y for t, p in zip(tips, pips)]

    if sum(finger_up) == 0:
        return 4
    if finger_up[0] and not any(finger_up[1:]):
        return 2
    if finger_up[0] and finger_up[1] and finger_up[2] and not finger_up[3]:
        return 5
    if finger_up[0] and finger_up[1] and not finger_up[2] and not finger_up[3]:
        return 3
    return 1

# ==========================================
# THREAD BACKGROUND: PROSES KAMERA & AI
# ==========================================
def webcam_gesture_tracker():
    cap = cv2.VideoCapture(0)
    cv2.waitKey(500)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.5, min_tracking_confidence=0.5)

    while shared_data["running"]:
        ret, frame = cap.read()
        if not ret:
            time.sleep(0.01)
            continue

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)

        local_mode = 1
        local_x, local_y, local_z = 0.0, 0.0, -12.0

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp.solutions.drawing_utils.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                local_mode = detect_gesture_mode(hand_landmarks)

                wrist = hand_landmarks.landmark[0]
                local_x = (wrist.x - 0.5) * 10.0
                local_y = -(wrist.y - 0.5) * 7.0

                pinky_mcp = hand_landmarks.landmark[17]
                distance = math.sqrt((wrist.x - pinky_mcp.x) ** 2 + (wrist.y - pinky_mcp.y) ** 2)
                local_z = -10.0 - (1.0 / (distance + 0.01)) * 0.2

        with lock:
            shared_data["mode"] = local_mode
            shared_data["target_x"] = local_x
            shared_data["target_y"] = local_y
            shared_data["target_z"] = local_z
            shared_data["frame"] = frame

    cap.release()


def draw_watermark(screen, font, text):
    watermark_surface = font.render(text, True, (180, 240, 255))
    watermark_rect = watermark_surface.get_rect(left=20, bottom=HEIGHT - 20)
    screen.blit(watermark_surface, watermark_rect)


def main():
    global current_pos, target_pos

    camera_thread = threading.Thread(target=webcam_gesture_tracker, daemon=True)
    camera_thread.start()
    time.sleep(1.0)

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("NEBULAHEART 3D - Crafted by Aii for Ade")
    cv2.namedWindow("Hand Sensor Monitor", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Hand Sensor Monitor", 360, 270)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(45, (WIDTH / HEIGHT), 0.1, 50.0)
    glMatrixMode(GL_MODELVIEW)
    glEnable(GL_DEPTH_TEST)

    clock = pygame.time.Clock()
    rotation_angle = 0.0
    hand_x, hand_y, hand_z = 0.0, 0.0, -12.0
    font = pygame.font.SysFont("arial", 18, bold=True)
    start_time = time.time()

    while shared_data["running"]:
        pygame.event.pump()
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                shared_data["running"] = False

        with lock:
            current_mode = shared_data["mode"]
            target_hand_x = shared_data["target_x"]
            target_hand_y = shared_data["target_y"]
            target_hand_z = shared_data["target_z"]
            frame = shared_data["frame"]

        if frame is not None:
            mode_labels = {
                1: "NEBULA ROTATION",
                2: "SATURNUS 3D",
                3: "AII Sayang ADE",
                4: "CRIMSON HEART",
                5: "AURORA SWIRL",
            }
            cv2.putText(frame, f"MODE: {mode_labels[current_mode]}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            cv2.putText(frame, "Gesture: open / index / peace / fist", (10, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
            cv2.imshow("Hand Sensor Monitor", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                shared_data["running"] = False

        glClearColor(0.0, 0.0, 0.0, 1.0)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()

        hand_x += (target_hand_x - hand_x) * 0.25
        hand_y += (target_hand_y - hand_y) * 0.25
        hand_z += (target_hand_z - hand_z) * 0.25

        elapsed = time.time() - start_time

        if current_mode == 1:
            target_pos = pos_space
            rotation_angle += 0.5
        elif current_mode == 2:
            target_pos = pos_planet
            rotation_angle += 2.0
        elif current_mode == 3:
            target_pos = pos_text
            rotation_angle = 0.0
        elif current_mode == 4:
            target_pos = pos_heart
            rotation_angle += 1.5
        elif current_mode == 5:
            target_pos = pos_aurora
            rotation_angle += 1.2

        current_pos += (target_pos - current_pos) * 0.15

        if current_mode in [2, 3, 4]:
            glTranslatef(hand_x, hand_y, hand_z)
            if current_mode == 2:
                glRotatef(25, 1.0, 0.0, 0.5)
        else:
            glTranslatef(0.0, 0.0, -12.0)

        glRotatef(rotation_angle, 0.0, 1.0, 0.0)

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glPointSize(4.5)

        glBegin(GL_POINTS)
        for i in range(NUM_PARTICLES):
            if current_mode == 1:
                pulse = 0.35 + 0.22 * math.sin(elapsed * 1.4 + i * 0.015)
                r = 0.52 + 0.18 * math.sin(elapsed * 0.9 + i * 0.01)
                g = 0.18 + 0.24 * math.cos(elapsed * 1.2 + i * 0.008)
                b = 0.85 + 0.12 * math.sin(elapsed * 1.6 + i * 0.02)
                alpha = 0.72 + 0.14 * (1.0 + math.sin(elapsed * 1.3 + i * 0.01)) / 2.0
                glColor4f(r, g, b, alpha)
            elif current_mode == 2:
                if i >= 700:
                    glColor4f(1.0, 0.7, 0.3, 0.6)
                else:
                    glColor4f(1.0, 0.45, 0.1, 0.9)
            elif current_mode == 3:
                glColor4f(0.0, 0.86, 1.0, 0.92)
            elif current_mode == 4:
                pulse = 0.65 + 0.25 * math.sin(elapsed * 3.2 + i * 0.02)
                glColor4f(0.82 + 0.08 * pulse, 0.08 + 0.03 * pulse, 0.28 + 0.08 * pulse, 0.92)
            elif current_mode == 5:
                pulse = 0.5 + 0.25 * math.sin(elapsed * 2.6 + i * 0.018)
                glColor4f(0.15 + 0.18 * pulse, 0.45 + 0.2 * pulse, 0.95 - 0.1 * pulse, 0.9)
            else:
                glColor4f(0.1, 0.5, 1.0, 0.8)

            glVertex3f(current_pos[i, 0], current_pos[i, 1], current_pos[i, 2])
        glEnd()

        draw_watermark(screen, font, "Made by Aii for Ade")
        pygame.display.flip()
        clock.tick(60)

    cv2.destroyAllWindows()
    pygame.quit()


if __name__ == "__main__":
    main()