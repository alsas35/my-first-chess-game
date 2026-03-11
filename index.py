import pygame
import sys

# --- CONFIGURATION ---
WIDTH, HEIGHT = 400, 400
LOG_WIDTH = 180
SCREEN_WIDTH = WIDTH + LOG_WIDTH
SQ_SIZE = WIDTH // 8
START_TIME = 600000 

WHITE_SQ, GREEN_SQ = (235, 235, 208), (119, 148, 85)
HIGHLIGHT, RED = (186, 202, 68), (255, 100, 100)
PANEL_BG, TEXT_COLOR = (40, 40, 40), (255, 255, 255)

UNICODE_PIECES = {
    'wK': '\u2654', 'wQ': '\u2655', 'wR': '\u2656', 'wB': '\u2657', 'wN': '\u2658', 'wp': '\u2659',
    'bK': '\u265A', 'bQ': '\u265B', 'bR': '\u265C', 'bB': '\u265D', 'bN': '\u265E', 'bp': '\u265F'
}
PIECE_VALUES = {'p': 1, 'N': 3, 'B': 3, 'R': 5, 'Q': 9, 'K': 0}

# --- ENGINE FUNCTIONS ---

def is_path_clear(board, r1, c1, r2, c2):
    dr = 0 if r1 == r2 else (1 if r2 > r1 else -1)
    dc = 0 if c1 == c2 else (1 if c2 > c1 else -1)
    curr_r, curr_c = r1 + dr, c1 + dc
    while (curr_r, curr_c) != (r2, c2):
        if board[curr_r][curr_c] != "--": return False
        curr_r, curr_c = curr_r + dr, curr_c + dc
    return True

def is_valid_move(board, start, end):
    r1, c1 = start; r2, c2 = end
    p = board[r1][c1]; target = board[r2][c2]
    if p == "--" or (target != "--" and target[0] == p[0]): return False
    ptype, color = p[1], p[0]
    rd, cd = abs(r1-r2), abs(c1-c2)
    
    if ptype == 'p':
        dir = -1 if color == 'w' else 1
        if c1 == c2 and r2 == r1 + dir and target == "--": return True
        if c1 == c2 and r1 == (6 if color == 'w' else 1) and r2 == r1 + 2*dir:
            return board[r1+dir][c1] == "--" and target == "--"
        if cd == 1 and r2 == r1 + dir and target != "--": return True
    elif ptype == 'N': return (rd, cd) in [(2,1), (1,2)]
    elif ptype == 'R': return (r1 == r2 or c1 == c2) and is_path_clear(board, r1, c1, r2, c2)
    elif ptype == 'B': return rd == cd and is_path_clear(board, r1, c1, r2, c2)
    elif ptype == 'Q': return (rd == cd or r1 == r2 or c1 == c2) and is_path_clear(board, r1, c1, r2, c2)
    elif ptype == 'K': return rd <= 1 and cd <= 1
    return False

def find_king(board, color):
    for r in range(8):
        for c in range(8):
            if board[r][c] == color + 'K': return (r, c)
    return None

def is_in_check(board, color):
    k_pos = find_king(board, color)
    if not k_pos: return False
    opp = 'b' if color == 'w' else 'w'
    for r in range(8):
        for c in range(8):
            if board[r][c].startswith(opp):
                if is_valid_move(board, (r, c), k_pos): return True
    return False

# --- UI FUNCTIONS ---

def draw_end_screen(screen, text):
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(180)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))
    
    font = pygame.font.SysFont("arial", 36, bold=True)
    txt_surf = font.render(text, True, (255, 255, 255))
    screen.blit(txt_surf, txt_surf.get_rect(center=(WIDTH//2, HEIGHT//2 - 40)))
    
    btn_font = pygame.font.SysFont("arial", 20)
    exit_txt = btn_font.render("Press 'E' to Exit", True, (200, 200, 200))
    screen.blit(exit_txt, exit_txt.get_rect(center=(WIDTH//2, HEIGHT//2 + 20)))

def draw_board(screen, board, selected, turn):
    in_check = is_in_check(board, 'w' if turn else 'b')
    k_pos = find_king(board, 'w' if turn else 'b')
    for r in range(8):
        for c in range(8):
            color = WHITE_SQ if (r + c) % 2 == 0 else GREEN_SQ
            if selected == (r, c): color = HIGHLIGHT
            if in_check and (r, c) == k_pos: color = RED
            pygame.draw.rect(screen, color, (c*SQ_SIZE, r*SQ_SIZE, SQ_SIZE, SQ_SIZE))
            if board[r][c] != "--":
                p_font = pygame.font.SysFont("segoeuisymbol", SQ_SIZE-10)
                txt = p_font.render(UNICODE_PIECES[board[r][c]], True, (0,0,0))
                screen.blit(txt, txt.get_rect(center=(c*SQ_SIZE+SQ_SIZE//2, r*SQ_SIZE+SQ_SIZE//2)))

# --- MAIN LOOP ---

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, HEIGHT))
    pygame.display.set_caption("Chess Sandbox with Win Screen")
    board = [["bR","bN","bB","bQ","bK","bB","bN","bR"], ["bp"]*8] + [["--"]*8 for _ in range(4)] + [["wp"]*8, ["wR","wN","wB","wQ","wK","wB","wN","wR"]]
    
    w_to_move, game_over, win_text = True, False, ""
    w_time, b_time = START_TIME, START_TIME
    w_caps, b_caps = [], []
    selected, clicks = (), []
    last_tick = pygame.time.get_ticks()

    while True:
        now = pygame.time.get_ticks(); elapsed = now - last_tick; last_tick = now
        if not game_over:
            if w_to_move: w_time -= elapsed
            else: b_time -= elapsed
            if w_time <= 0 or b_time <= 0:
                game_over = True; win_text = "TIME OUT!"

        screen.fill(PANEL_BG)
        draw_board(screen, board, selected, w_to_move)
        
        # Sidebar UI
        ui_font = pygame.font.SysFont("arial", 14)
        score = sum(PIECE_VALUES[p[1]] for p in w_caps) - sum(PIECE_VALUES[p[1]] for p in b_caps)
        screen.blit(ui_font.render(f"Score: {score:+d}", True, TEXT_COLOR), (WIDTH+10, 10))
        for i, p in enumerate(w_caps): screen.blit(ui_font.render(UNICODE_PIECES[p], True, TEXT_COLOR), (WIDTH+10+(i%6)*25, 40+(i//6)*25))
        for i, p in enumerate(b_caps): screen.blit(ui_font.render(UNICODE_PIECES[p], True, TEXT_COLOR), (WIDTH+10+(i%6)*25, 140+(i//6)*25))
        screen.blit(ui_font.render(f"Black: {max(0, b_time)//60000:02d}:{(max(0, b_time)//1000)%60:02d}", True, TEXT_COLOR), (WIDTH+10, 310))
        screen.blit(ui_font.render(f"White: {max(0, w_time)//60000:02d}:{(max(0, w_time)//1000)%60:02d}", True, TEXT_COLOR), (WIDTH+10, 340))
        
        reset_btn = pygame.Rect(WIDTH+10, HEIGHT-40, LOG_WIDTH-20, 30)
        pygame.draw.rect(screen, (80, 80, 80), reset_btn, border_radius=5)
        screen.blit(ui_font.render("RESET", True, TEXT_COLOR), ui_font.render("RESET", True, TEXT_COLOR).get_rect(center=reset_btn.center))

        if game_over: draw_end_screen(screen, win_text)

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and game_over:
                if event.key == pygame.K_e: pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                if reset_btn.collidepoint(pos): main(); return
                if not game_over and pos[0] < WIDTH:
                    r, c = pos[1]//SQ_SIZE, pos[0]//SQ_SIZE
                    if not clicks and board[r][c].startswith('w' if w_to_move else 'b'):
                        selected, clicks = (r, c), [(r, c)]
                    elif clicks:
                        sr, sc = clicks[0]
                        if is_valid_move(board, (sr, sc), (r, c)):
                            tmp = board[r][c]; p = board[sr][sc]
                            board[r][c], board[sr][sc] = p, "--"
                            if is_in_check(board, 'w' if w_to_move else 'b'):
                                board[sr][sc], board[r][c] = p, tmp
                            else:
                                if tmp != "--": (w_caps if w_to_move else b_caps).append(tmp)
                                if tmp == 'bK': game_over = True; win_text = "WHITE WINS!"
                                if tmp == 'wK': game_over = True; win_text = "BLACK WINS!"
                                w_to_move = not w_to_move
                        selected, clicks = (), []
        pygame.display.flip()

if __name__ == "__main__": main()
