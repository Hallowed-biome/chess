import pygame
import chess
import os

pygame.init()
info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

BOARD_SIZE = WIDTH
SQ_SIZE = BOARD_SIZE // 8
OFFSET_Y = (HEIGHT - BOARD_SIZE) // 2

PIECE_MAP = {
    'P': 'w_pawn', 'R': 'w_rook', 'N': 'w_knight',
    'B': 'w_bishop', 'Q': 'w_queen', 'K': 'w_king',
    'p': 'b_pawn', 'r': 'b_rook', 'n': 'b_knight',
    'b': 'b_bishop', 'q': 'b_queen', 'k': 'b_king'
}

PIECES = {}
for symbol, name in PIECE_MAP.items():
    path = os.path.join("assets", f"{name}.png")
    if os.path.exists(path):
        img = pygame.image.load(path).convert_alpha()
        PIECES[symbol] = pygame.transform.smoothscale(img, (SQ_SIZE, SQ_SIZE))

board = chess.Board()
selected_sq = None
valid_moves = []

font = pygame.font.SysFont(None, int(WIDTH * 0.065))
reset_btn = pygame.Rect(WIDTH // 2 - 140, OFFSET_Y - 100, 280, 65)

def get_status_text():
    if board.is_checkmate():
        winner = "PRETAS" if board.turn == chess.WHITE else "BRANCAS"
        return f"XEQUE-MATE! {winner} VENCEM"
    if board.is_stalemate() or board.is_insufficient_material():
        return "EMPATE!"
    if board.is_check():
        turn_str = "BRANCAS" if board.turn == chess.WHITE else "PRETAS"
        return f"XEQUE! Vez: {turn_str}"
    return "Vez: BRANCAS" if board.turn == chess.WHITE else "Vez: PRETAS"

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos

            if reset_btn.collidepoint(mx, my):
                board.reset()
                selected_sq = None
                valid_moves = []
                continue

            if board.is_game_over():
                continue

            col = mx // SQ_SIZE
            row = (my - OFFSET_Y) // SQ_SIZE

            if 0 <= row < 8 and 0 <= col < 8:
                sq = chess.square(col, 7 - row)

                if selected_sq is None:
                    piece = board.piece_at(sq)
                    if piece and piece.color == board.turn:
                        selected_sq = sq
                        valid_moves = [m.to_square for m in board.legal_moves if m.from_square == sq]
                else:
                    move = chess.Move(selected_sq, sq)
                    if chess.Move(selected_sq, sq, promotion=chess.QUEEN) in board.legal_moves:
                        move = chess.Move(selected_sq, sq, promotion=chess.QUEEN)

                    if move in board.legal_moves:
                        board.push(move)
                        selected_sq = None
                        valid_moves = []
                    else:
                        piece = board.piece_at(sq)
                        if piece and piece.color == board.turn:
                            selected_sq = sq
                            valid_moves = [m.to_square for m in board.legal_moves if m.from_square == sq]
                        else:
                            selected_sq = None
                            valid_moves = []

    screen.fill((25, 25, 28))

    pygame.draw.rect(screen, (65, 125, 175), reset_btn, border_radius=14)
    btn_txt = font.render("REINICIAR", True, (255, 255, 255))
    screen.blit(btn_txt, btn_txt.get_rect(center=reset_btn.center))

    status_txt = font.render(get_status_text(), True, (235, 235, 235))
    screen.blit(status_txt, status_txt.get_rect(center=(WIDTH // 2, OFFSET_Y + BOARD_SIZE + 60)))

    for r in range(8):
        for c in range(8):
            sq = chess.square(c, 7 - r)
            color = (238, 238, 210) if (r + c) % 2 == 0 else (118, 150, 86)

            if sq == selected_sq:
                color = (186, 202, 68)

            rect = (c * SQ_SIZE, OFFSET_Y + r * SQ_SIZE, SQ_SIZE, SQ_SIZE)
            pygame.draw.rect(screen, color, rect)

            if sq in valid_moves:
                center = (c * SQ_SIZE + SQ_SIZE // 2, OFFSET_Y + r * SQ_SIZE + SQ_SIZE // 2)
                pygame.draw.circle(screen, (80, 80, 80), center, SQ_SIZE // 6)

            piece = board.piece_at(sq)
            if piece and piece.symbol() in PIECES:
                screen.blit(PIECES[piece.symbol()], (c * SQ_SIZE, OFFSET_Y + r * SQ_SIZE))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
