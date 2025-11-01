from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import random
import math

DEFAULT_CAMERA_HEIGHT = 30
MIN_CAMERA_HEIGHT = 10
MAX_CAMERA_HEIGHT = 50
CAMERA_ROTATION_SPEED = 2
FPP_LOOK_AHEAD_DISTANCE = 3

board_size = 30
cell_size = 2

tree = None
food_stack = [] 
food_timer = 30
last_food_time = 0
combo_count = 0
size = 3  
snake = []
food = None
energy_drink = None
direction = (1, 0)
board_angle = 0
last_move_time = 0
score = 0
missed_foods = 0  
food_count = 0
game_over = False
move_interval = 1.0
obstacle_hit_count = 0
cheat_mode = False
camera_mode = "TPP"

obstacles = []
for i in range(10):
    obstacles.append((random.randint(0, board_size - 1), random.randint(0, board_size - 1)))

camera_distance = 60
camera_angle_x = 45
camera_angle_y = 30
camera_height = DEFAULT_CAMERA_HEIGHT
fpp_camera_distance = 2
start_time = 9999
current_time = start_time

def get_time():
    global current_time
    current_time += 0.016
    return current_time

def init_snake():
    global snake
    start_x = board_size // 2
    start_y = board_size // 2
    snake = []
    for i in range(3):
        snake.append((start_x - i, start_y))

def spawn_food():
    global food, food_timer, last_food_time, food_stack
    while True:
        new_food = (random.randint(0, board_size-1), random.randint(0, board_size-1))
        if new_food not in snake and new_food not in obstacles:
            food_stack = [(new_food[0], new_food[1], 0)]
            food = new_food
            food_timer = 30
            last_food_time = get_time()
            break

def reset_game():
    global snake, food, energy_drink, direction, last_move_time
    global score, game_over, move_interval, food_count
    global board_angle, obstacle_hit_count, cheat_mode, camera_mode
    global size, food_timer, last_food_time, combo_count, food_stack
    global missed_foods, start_time, current_time
    
    start_time = math.floor(math.pi * 1e7)
    current_time = start_time
    missed_foods = 0
    size = 3
    food_timer = 30
    last_food_time = get_time()
    combo_count = 0
    food_stack = []
    init_snake()
    spawn_food()
    energy_drink = None
    direction = (1, 0)
    last_move_time = get_time()
    score = 0
    food_count = 0
    game_over = False
    move_interval = 1.0
    board_angle = 0
    obstacle_hit_count = 0
    cheat_mode = False
    camera_mode = "TPP"


def cheat_mode_path(start_x, start_y):
    def heuristic(x, y):
        dx = abs(x - food[0])
        if dx > board_size // 2:
            dx = board_size - dx
        dy = abs(y - food[1])
        if dy > board_size // 2:
            dy = board_size - dy
        return dx + dy

    import heapq
    list_1 = []
    heapq.heappush(list_1, (heuristic(start_x, start_y), start_x, start_y))
    
    dict_1 = {(start_x, start_y): True}
    visited_node= {}
    
    parent_node = {}
    
    g_of_n = {}
    f_of_n = {}

    for x in range(board_size):
        for y in range(board_size):
            g_of_n[(x, y)] = 9999
            f_of_n[(x, y)] = 9999
    g_of_n[(start_x, start_y)] = 0
    f_of_n[(start_x, start_y)] = heuristic(start_x, start_y)

    while list_1:
        current_f, current_x, current_y = heapq.heappop(list_1)
        current = (current_x, current_y)
        
        if current in visited_node:
            continue
            
        if current == food:
            path = []
            while current in parent_node:
                path.append(current)
                current = parent_node[current]
            if path:
                return path[-1]
            else:
                return None

        visited_node[current] = True
        del dict_1[current]

        for direction in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            neighbor_x = (current[0] + direction[0]) % board_size
            neighbor_y = (current[1] + direction[1]) % board_size
            neighbor = (neighbor_x, neighbor_y)
            
            if neighbor in visited_node:
                continue
            if neighbor in snake or neighbor in obstacles:
                continue
            
            tentative_g_of_n = g_of_n[current] + 1
            
            if tentative_g_of_n < g_of_n[neighbor]:
                parent_node[neighbor] = current
                g_of_n[neighbor] = tentative_g_of_n
                f_of_n[neighbor] = tentative_g_of_n + heuristic(neighbor_x, neighbor_y)
                
                if neighbor not in dict_1:
                    heapq.heappush(list_1, (f_of_n[neighbor], neighbor_x, neighbor_y))
                    dict_1[neighbor] = True
    return None  

def move_snake():
    global snake, food, energy_drink, score, game_over, last_move_time
    global food_count, move_interval, direction
    global obstacle_hit_count, cheat_mode, combo_count, last_food_time
    global food_stack
    
    if game_over:
        return
    
    current_time = get_time()
    
    if current_time - last_move_time < move_interval:
        return
    
    last_move_time = current_time
    
    start_x, start_y = snake[0]
    dx, dy = direction
    
    if cheat_mode and food:
        next_step = cheat_mode_path(start_x, start_y)
        if next_step:  
            dx = next_step[0] - start_x  
            dy = next_step[1] - start_y  
 
            if dx == 30:  
                dx = -1  
            elif dx == -30:  
                dx = 1 
    
            if dy == 30:  
                dy = -1  
            elif dy == -30:  
                dy = 1  
    
            direction = (dx, dy)
        dx, dy = direction 

    new_head = ((start_x + dx) % 30, (start_y + dy) % 30)
    
    if new_head in snake:
        game_over = True
        return
    
    if new_head in obstacles:
        obstacle_hit_count += 1
        if obstacle_hit_count >= 3:
            game_over = True
            return
    snake.insert(0, new_head)

    #food
    if new_head == food:
        current_time = get_time()
        time_since_last_food = current_time - last_food_time
        
        if time_since_last_food < 10:
            combo_count += 1
            score += combo_count 
        else:
            combo_count = 0
        
        score += 10
        food_count += 1
        last_food_time = current_time
        
        if food_stack:
            food_stack.pop()
        spawn_food()
    else:
        snake.pop()
       

def draw_cube(x, y, z, color):
    glPushMatrix()
    glTranslatef((x - board_size/2) * cell_size, (y - board_size/2) * cell_size, z)
    glColor3f(*color)
    glutSolidCube(cell_size * 0.9)
    glPopMatrix()

def draw_snake():
    if not snake:
        return
    
    head_color = (0.0, 1.0, 0.0)
    body_color = (0.0, 0.6, 0.0)
    
    draw_cube(snake[0][0], snake[0][1], 0, head_color)
    
    for segment in snake[1:]:
        draw_cube(segment[0], segment[1], 0, body_color)

def draw_food():
    if not food or tree:
        return
    x, y = food
    glPushMatrix()
    glColor3f(1.0, 0.0, 0.0)  # Red
    glTranslatef((x - 30 / 2) * 2, (y - 30 / 2) * 2, 0)
    glutSolidSphere(2 * 0.6, 20, 20)
    glPopMatrix()

def draw_obstacles():
    glPushMatrix()
    glRotatef(board_angle, 0, 0, 1)
    for obs in obstacles:
        draw_cube(obs[0], obs[1], 0, (0.5, 0.2, 0.2))
    glPopMatrix()


def draw_tree(x, y):
    glPushMatrix()
    glTranslatef((x - 30 / 2) * 2, (y - 30 / 2) * 2, 0)

    # Draw trunk
    glColor3f(0.55, 0.27, 0.07)  # Brown
    glPushMatrix()
    glTranslatef(0, 0, 0.5)
    glScalef(0.2, 0.4, 2.2)
    glutSolidCube(2*2)
    glPopMatrix()

    # Draw leaves
    glColor3f(0.0, 0.6, 0.0)  # Green
    glPushMatrix()
    glTranslatef(0, 0, 2.5)
    glutSolidSphere(2 * 2, 12, 12)
    glPopMatrix()
    glPopMatrix()

def draw_grid():
    half_size = (board_size * cell_size) / 2
    glPushMatrix()
    glRotatef(board_angle, 0, 0, 1)
    
    glBegin(GL_QUADS)
    glColor3f(0.2, 0.2, 0.8)
    glVertex3f(-40, -40, 0)
    glVertex3f(40, -40, 0)
    glVertex3f(40, 40, 0)
    glVertex3f(-40, 40, 0)
    glEnd()
    
    glBegin(GL_QUADS)
    for x in range(board_size):
        for y in range(board_size):
            if (x + y) % 2 == 0:
                glColor3f(0.6, 0.4, 0.2)
            else:
                glColor3f(0.8, 0.8, 0.8)
            
            x1 = -half_size + x * cell_size
            y1 = -half_size + y * cell_size
            x2 = x1 + cell_size
            y2 = y1 + cell_size
            
            glVertex3f(x1, y1, 0)
            glVertex3f(x2, y1, 0)
            glVertex3f(x2, y2, 0)
            glVertex3f(x1, y2, 0)
    glEnd()
    
    glPopMatrix()

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def mouseListener(button, state, x, y):
    global direction
    
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        if direction == (1, 0): direction = (0, 1)
        elif direction == (0, 1): direction = (-1, 0)
        elif direction == (-1, 0): direction = (0, -1)
        else: direction = (1, 0)
    
    elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        if direction == (1, 0): direction = (0, -1)
        elif direction == (0, -1): direction = (-1, 0)
        elif direction == (-1, 0): direction = (0, 1)
        else: direction = (1, 0)

def keyboardListener(key, x, y):
    global direction, game_over, board_angle, cheat_mode, camera_mode
    global camera_angle_x, camera_angle_y, camera_height
    
    if game_over and key == b'r':
        reset_game()
        return
    
    if key == b'c':
        cheat_mode = not cheat_mode
    
    if key == b'm':
        camera_mode = "FPP" if camera_mode == "TPP" else "TPP"
    
    if key == GLUT_KEY_UP:
        camera_height = min(MAX_CAMERA_HEIGHT, camera_height + 2)
    elif key == GLUT_KEY_DOWN:
        camera_height = max(MIN_CAMERA_HEIGHT, camera_height - 2)
    elif key == GLUT_KEY_LEFT:
        camera_angle_x = (camera_angle_x + CAMERA_ROTATION_SPEED) % 360
    elif key == GLUT_KEY_RIGHT:
        camera_angle_x = (camera_angle_x - CAMERA_ROTATION_SPEED) % 360

def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60, 1.25, 0.1, 1000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    
    if camera_mode == "TPP":
        rad_x = math.radians(camera_angle_x)
        rad_y = math.radians(camera_angle_y)
        
        camera_x = camera_distance * math.cos(rad_x) * math.cos(rad_y)
        camera_y = camera_distance * math.sin(rad_x) * math.cos(rad_y)
        camera_z = camera_height
        
        gluLookAt(
            camera_x, camera_y, camera_z,
            0, 0, 0,
            0, 0, 1
        )
    else:
        if not snake:
            return
            
        start_x, start_y = snake[0]
        head_pos = (
            (start_x - board_size/2) * cell_size,
            (start_y - board_size/2) * cell_size,
            0.5
        )
        
        dx, dy = direction
        
        camera_pos = (
            head_pos[0] - dx * fpp_camera_distance,
            head_pos[1] - dy * fpp_camera_distance,
            1.5
        )
        
        look_at = (head_pos[0] + dx * FPP_LOOK_AHEAD_DISTANCE, head_pos[1] + dy * FPP_LOOK_AHEAD_DISTANCE, 0.5)
        
        gluLookAt(
            camera_pos[0], camera_pos[1], camera_pos[2],
            look_at[0], look_at[1], look_at[2],
            0, 0, 1
        )

def idle():
    global food_timer, size, missed_foods, game_over
    
    if not game_over and food:
        food_timer -= 0.016
        if food_timer <= 0:
            size -= 1
            missed_foods += 1
            
            if missed_foods >= 10:
                game_over = True
            else:
                spawn_food()
    
    move_snake()
    glutPostRedisplay()

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    
    setupCamera()
    
    draw_grid()
    draw_obstacles()
    draw_snake()
    draw_food()

    draw_tree(2,28)
    draw_tree(28,28)
    draw_tree(28,2)
    draw_tree(2,2)
    
    
    draw_text(10, 760, f"Score: {score}")
    draw_text(10, 720, f"Length: {len(snake)}")
    draw_text(10, 680, f"Hits: {obstacle_hit_count} / {3}")
    draw_text(10, 640, f"Missed Foods: {missed_foods} / 10")

    if cheat_mode:
        draw_text(800, 640, "CHEAT MODE ON")
    else:
        draw_text(800, 640, "CHEAT MODE OFF")
    
    draw_text(800, 760, f"Camera: {camera_mode}")
    
    draw_text(800, 720, f"Food Timer: {max(0, int(food_timer))}s")
    draw_text(800, 680, f"Combo: {combo_count}x")
    
    if game_over:
        if missed_foods >= 10:
            draw_text(400, 400, "GAME OVER! Missed 10 foods. Press R to restart")
        else:
            draw_text(400, 400, "GAME OVER! Press R to restart")

    glutSwapBuffers()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Snake Island")
    reset_game()
    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(keyboardListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
    
    glutMainLoop()

if __name__ == "__main__":
    main()