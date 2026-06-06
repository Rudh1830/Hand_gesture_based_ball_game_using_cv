"""
Webcam-Based Hand Gesture Shooting Game - ENHANCED EDITION
Uses MediaPipe for hand tracking and OpenCV for rendering
Features: Multiple ball types, difficulty progression, combo system, lives, high score tracking
"""
import cv2
import mediapipe as mp
import numpy as np
import random
import math
import time
import os
# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)

# Game constants
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
FPS = 30
MAX_BALLS = 10
BASE_SPAWN_INTERVAL = 45
COLLISION_THRESHOLD = 50

# Ball types configuration
BALL_TYPES = {
    'small': {'radius': 15, 'points': 200, 'speed_mult': 1.5, 'color_range': (0, 100, 255)},
    'medium': {'radius': 30, 'points': 100, 'speed_mult': 1.0, 'color_range': (0, 255, 200)},
    'large': {'radius': 45, 'points': 50, 'speed_mult': 0.7, 'color_range': (100, 255, 100)}
}

# Combo system constants
COMBO_TIMEOUT = 2.0  # Seconds to maintain combo
COMBO_BONUSES = {2: 50, 3: 150, 4: 300, 5: 500}

# Particle class for visual effects
class Particle:
    def __init__(self, x, y, vx, vy, color, lifetime=1.0):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.lifetime = lifetime
        self.age = 0
        self.size = random.randint(2, 5)
    
    def update(self, dt):
        self.x += self.vx
        self.y += self.vy
        self.age += dt
        # Slow down particles
        self.vx *= 0.95
        self.vy *= 0.95
        return self.age < self.lifetime
    
    def draw(self, frame):
        alpha = 1 - (self.age / self.lifetime)
        color = tuple(int(c * alpha) for c in self.color)
        cv2.circle(frame, (int(self.x), int(self.y)), self.size, color, -1)

# Trail point class
class TrailPoint:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.age = 0
        self.max_age = 0.5
    
    def update(self, dt):
        self.age += dt
        return self.age < self.max_age
    
    def draw(self, frame):
        alpha = 1 - (self.age / self.max_age)
        size = int(3 * alpha)
        if size > 0:
            color = tuple(int(c * alpha) for c in self.color)
            cv2.circle(frame, (int(self.x), int(self.y)), size, color, -1)

# Game state variables
class Ball:
    def __init__(self, difficulty_level=1):
        self.difficulty_level = difficulty_level
        self.trail_points = []
        self.respawn()
    
    def respawn(self):
        """Spawn ball at random position with random velocity"""
        # Randomly select ball type
        self.type = random.choice(list(BALL_TYPES.keys()))
        config = BALL_TYPES[self.type]
        
        self.radius = config['radius']
        self.points = config['points']
        base_speed = 3 + (self.difficulty_level * 0.5)
        self.speed = base_speed * config['speed_mult']
        
        self.x = random.randint(self.radius, WINDOW_WIDTH - self.radius)
        self.y = random.randint(self.radius, WINDOW_HEIGHT - self.radius)
        self.vx = random.choice([-1, 1]) * self.speed
        self.vy = random.choice([-1, 1]) * self.speed
        self.alive = True
        
        # Color based on type
        cr, cg, cb = config['color_range']
        self.color = (random.randint(0, cr), random.randint(cg//2, cg), random.randint(cb//2, cb))
        
        self.trail_points = []
    
    def update(self, dt):
        """Update ball position and handle boundary collisions"""
        if not self.alive:
            return
        
        # Update position
        self.x += self.vx
        self.y += self.vy
        
        # Add trail point
        self.trail_points.append(TrailPoint(self.x, self.y, self.color))
        
        # Update and remove old trail points
        self.trail_points = [tp for tp in self.trail_points if tp.update(dt)]
        
        # Boundary collision detection
        if self.x - self.radius <= 0 or self.x + self.radius >= WINDOW_WIDTH:
            self.vx *= -1
            self.x = max(self.radius, min(self.x, WINDOW_WIDTH - self.radius))
        
        if self.y - self.radius <= 0 or self.y + self.radius >= WINDOW_HEIGHT:
            self.vy *= -1
            self.y = max(self.radius, min(self.y, WINDOW_HEIGHT - self.radius))
    
    def draw(self, frame):
        """Draw the ball with glow effect on the frame"""
        if self.alive:
            # Draw trail
            for tp in self.trail_points:
                tp.draw(frame)
            
            # Draw glow effect (outer rings)
            for i in range(3, 0, -1):
                alpha = 0.3 / i
                glow_color = tuple(int(c * alpha) for c in self.color)
                cv2.circle(frame, (int(self.x), int(self.y)), self.radius + i*3, glow_color, 2)
            
            # Draw main ball
            cv2.circle(frame, (int(self.x), int(self.y)), self.radius, self.color, -1)
            cv2.circle(frame, (int(self.x), int(self.y)), self.radius, (255, 255, 255), 2)
            
            # Draw point value in center for larger balls
            if self.radius >= 30:
                cv2.putText(frame, str(self.points), (int(self.x) - 20, int(self.y) + 5),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

# High score management
def load_high_score():
    """Load high score from file"""
    try:
        if os.path.exists('highscore.txt'):
            with open('highscore.txt', 'r') as f:
                return int(f.read().strip())
    except:
        pass
    return 0

def save_high_score(score):
    """Save high score to file"""
    try:
        with open('highscore.txt', 'w') as f:
            f.write(str(score))
    except:
        pass

# Game statistics
score = 0
high_score = load_high_score()
balls_destroyed = 0
lives = 3
difficulty_level = 1
game_over = False

# Combo system
combo_count = 0
last_hit_time = 0
combo_bonus_total = 0

# Initialize balls list and spawn timer
balls = []
particles = []
spawn_timer = 0
spawn_interval = BASE_SPAWN_INTERVAL

# Screen shake
screen_shake = 0
shake_offset_x = 0
shake_offset_y = 0

# Initialize webcam
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, WINDOW_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, WINDOW_HEIGHT)

# Time tracking
last_time = time.time()

print("=" * 60)
print("HAND GESTURE SHOOTING GAME - ENHANCED EDITION")
print("=" * 60)
print("Instructions:")
print("  - Point your index finger at the moving balls to shoot them")
print("  - Different ball sizes give different points:")
print("    * Small (fast) = 200 points")
print("    * Medium = 100 points")
print("    * Large (slow) = 50 points")
print("  - Destroy balls quickly for COMBO bonuses!")
print("  - You have 3 lives - don't let too many balls escape!")
print("  - Difficulty increases as you score more")
print("  - Press 'q' to quit, 'r' to restart")
print("=" * 60)

# Main game loop
while True:
    # Calculate delta time
    current_time = time.time()
    dt = current_time - last_time
    last_time = current_time
    
    if dt > 0.1:  # Cap dt to prevent huge jumps
        dt = 0.1
    
    # Capture frame from webcam
    ret, frame = cap.read()
    if not ret:
        print("Error: Failed to capture frame from webcam")
        break
    
    # Flip frame horizontally for mirror effect
    frame = cv2.flip(frame, 1)
    
    # Create game canvas (dark blue gradient background)
    game_frame = np.zeros((WINDOW_HEIGHT, WINDOW_WIDTH, 3), dtype=np.uint8)
    # Gradient background
    for y in range(WINDOW_HEIGHT):
        intensity = int(20 + (y / WINDOW_HEIGHT) * 20)
        game_frame[y, :] = (intensity, intensity // 2, 0)
    
    # Apply screen shake
    if screen_shake > 0:
        shake_offset_x = random.randint(-screen_shake, screen_shake)
        shake_offset_y = random.randint(-screen_shake, screen_shake)
        screen_shake = max(0, screen_shake - 1)
    else:
        shake_offset_x = 0
        shake_offset_y = 0
    
    # Convert frame to RGB for MediaPipe
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Process hand detection
    results = hands.process(rgb_frame)
    
    if not game_over:
        # Hand tracking and collision detection
        finger_tip_pos = None
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw hand skeleton on game frame
                mp_drawing.draw_landmarks(
                    game_frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(121, 22, 76), thickness=2, circle_radius=4),
                    mp_drawing.DrawingSpec(color=(250, 44, 250), thickness=2, circle_radius=2)
                )
                
                # Get index finger tip position (landmark 8)
                index_finger_tip = hand_landmarks.landmark[8]
                
                # Convert normalized coordinates to pixel coordinates
                finger_x = int(index_finger_tip.x * WINDOW_WIDTH)
                finger_y = int(index_finger_tip.y * WINDOW_HEIGHT)
                finger_tip_pos = (finger_x, finger_y)
                
                # Draw shooting indicator (crosshair) at finger tip
                cv2.circle(game_frame, finger_tip_pos, 15, (0, 255, 255), 2)
                cv2.line(game_frame, (finger_x - 20, finger_y), (finger_x + 20, finger_y), (0, 255, 255), 2)
                cv2.line(game_frame, (finger_x, finger_y - 20), (finger_x, finger_y + 20), (0, 255, 255), 2)
                
                # Collision detection using Euclidean distance
                for ball in balls[:]:
                    if ball.alive:
                        distance = math.sqrt((finger_x - ball.x) ** 2 + (finger_y - ball.y) ** 2)
                        
                        if distance < (COLLISION_THRESHOLD + ball.radius):
                            # Ball destroyed!
                            balls_destroyed += 1
                            score += ball.points
                            
                            # Combo system
                            if current_time - last_hit_time < COMBO_TIMEOUT:
                                combo_count += 1
                            else:
                                combo_count = 1
                            last_hit_time = current_time
                            
                            # Add combo bonus
                            if combo_count >= 2:
                                bonus = COMBO_BONUSES.get(combo_count, 500)
                                score += bonus
                                combo_bonus_total += bonus
                            
                            # Screen shake
                            screen_shake = 5 + (combo_count * 2)
                            
                            # Create explosion particles
                            num_particles = 30 + (combo_count * 10)
                            for _ in range(num_particles):
                                angle = random.uniform(0, 2 * math.pi)
                                speed = random.uniform(2, 8)
                                vx = speed * math.cos(angle)
                                vy = speed * math.sin(angle)
                                particles.append(Particle(ball.x, ball.y, vx, vy, ball.color, 0.8))
                            
                            # Remove ball from list
                            balls.remove(ball)
                            break
        
        # Check combo timeout
        if current_time - last_hit_time > COMBO_TIMEOUT and combo_count > 0:
            combo_count = 0
        
        # Update difficulty based on score
        difficulty_level = 1 + (score // 1000)
        spawn_interval = max(20, BASE_SPAWN_INTERVAL - (difficulty_level * 3))
        
        # Spawn timer logic
        spawn_timer += 1
        if spawn_timer >= spawn_interval and len(balls) < MAX_BALLS:
            balls.append(Ball(difficulty_level))
            spawn_timer = 0
        
        # Update all balls physics
        for ball in balls:
            ball.update(dt)
        
        # Update particles
        particles = [p for p in particles if p.update(dt)]
    
    # Draw all particles
    for particle in particles:
        particle.draw(game_frame)
    
    # Draw all balls
    for ball in balls:
        ball.draw(game_frame)
    
    # Draw improved HUD with backgrounds
    def draw_text_with_bg(frame, text, pos, font_scale=1, thickness=2, text_color=(255, 255, 255), bg_color=(0, 0, 0)):
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)[0]
        x, y = pos
        padding = 8
        cv2.rectangle(frame, (x - padding, y - text_size[1] - padding), 
                     (x + text_size[0] + padding, y + padding), bg_color, -1)
        cv2.rectangle(frame, (x - padding, y - text_size[1] - padding), 
                     (x + text_size[0] + padding, y + padding), (100, 100, 100), 2)
        cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, text_color, thickness)
    
    # Score and high score
    draw_text_with_bg(game_frame, f"Score: {score}", (20, 40), 1, 2, (255, 255, 255), (20, 20, 80))
    draw_text_with_bg(game_frame, f"High Score: {high_score}", (20, 85), 0.7, 2, (255, 215, 0), (20, 20, 80))
    
    # Difficulty level
    draw_text_with_bg(game_frame, f"Level: {difficulty_level}", (20, 130), 0.8, 2, (100, 255, 100), (20, 20, 80))
    
    # Lives display with hearts
    hearts_x = WINDOW_WIDTH - 200
    cv2.putText(game_frame, "Lives:", (hearts_x, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    for i in range(lives):
        heart_x = hearts_x + 80 + (i * 35)
        cv2.circle(game_frame, (heart_x, 35), 12, (0, 0, 255), -1)
        cv2.circle(game_frame, (heart_x + 12, 35), 12, (0, 0, 255), -1)
        cv2.ellipse(game_frame, (heart_x + 6, 45), (18, 15), 0, 0, 180, (0, 0, 255), -1)
    
    # Combo display
    if combo_count >= 2:
        combo_text = f"{combo_count}x COMBO! +{COMBO_BONUSES.get(combo_count, 500)}"
        combo_color = (0, 255, 255) if combo_count < 4 else (0, 165, 255)
        combo_size = 1.2 if combo_count >= 4 else 1.0
        draw_text_with_bg(game_frame, combo_text, (WINDOW_WIDTH // 2 - 150, 60), 
                         combo_size, 3, combo_color, (100, 50, 0))
    
    # Spawn timer progress bar
    bar_width = 300
    bar_height = 15
    bar_x = (WINDOW_WIDTH - bar_width) // 2
    bar_y = WINDOW_HEIGHT - 40
    cv2.rectangle(game_frame, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (50, 50, 50), -1)
    progress = int((spawn_timer / spawn_interval) * bar_width)
    cv2.rectangle(game_frame, (bar_x, bar_y), (bar_x + progress, bar_y + bar_height), (0, 255, 100), -1)
    cv2.rectangle(game_frame, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (200, 200, 200), 2)
    cv2.putText(game_frame, "Next Ball", (bar_x + bar_width // 2 - 50, bar_y - 5), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    
    # Game over screen
    if game_over:
        overlay = game_frame.copy()
        cv2.rectangle(overlay, (WINDOW_WIDTH // 2 - 300, WINDOW_HEIGHT // 2 - 150),
                     (WINDOW_WIDTH // 2 + 300, WINDOW_HEIGHT // 2 + 150), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.8, game_frame, 0.2, 0, game_frame)
        
        cv2.putText(game_frame, "GAME OVER!", (WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2 - 80),
                   cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 4)
        cv2.putText(game_frame, f"Final Score: {score}", (WINDOW_WIDTH // 2 - 140, WINDOW_HEIGHT // 2 - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)
        cv2.putText(game_frame, f"High Score: {high_score}", (WINDOW_WIDTH // 2 - 130, WINDOW_HEIGHT // 2 + 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 215, 0), 2)
        cv2.putText(game_frame, f"Balls Destroyed: {balls_destroyed}", (WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2 + 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.9, (200, 200, 200), 2)
        cv2.putText(game_frame, "Press 'R' to Restart or 'Q' to Quit", (WINDOW_WIDTH // 2 - 220, WINDOW_HEIGHT // 2 + 110),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (150, 150, 150), 2)
    
    # Display frame
    cv2.imshow('Hand Gesture Shooting Game - Enhanced', game_frame)
    
    # Handle keyboard input
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        print(f"\nGame Ended! Final Score: {score}")
        print(f"High Score: {high_score}")
        print(f"Total Balls Destroyed: {balls_destroyed}")
        break
    elif key == ord('r'):
        # Restart game
        score = 0
        balls_destroyed = 0
        lives = 3
        difficulty_level = 1
        combo_count = 0
        combo_bonus_total = 0
        balls = []
        particles = []
        spawn_timer = 0
        game_over = False
        print("Game restarted!")

# Save high score if new record
if score > high_score:
    save_high_score(score)
    print(f"NEW HIGH SCORE: {score}!")

# Cleanup
cap.release()
cv2.destroyAllWindows()
hands.close()
