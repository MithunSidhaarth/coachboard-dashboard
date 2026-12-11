import chess, random, json, time

rng = random.Random(7)

def mate_in_1_moves(board):
    out = []
    for m in board.legal_moves:
        board.push(m)
        if board.is_checkmate():
            out.append(m)
        board.pop()
    return out

def forces_mate_in_2(board, m1):
    # after solver plays m1, EVERY opponent reply must allow solver a mate-in-1
    board.push(m1)
    if board.is_checkmate():
        board.pop(); return None  # that's a mate-in-1, not 2
    if board.is_stalemate() or not list(board.legal_moves):
        board.pop(); return None
    chosen_reply = None; mating = None
    ok = True
    for reply in board.legal_moves:
        board.push(reply)
        m1s = mate_in_1_moves(board)
        if not m1s:
            ok = False
        else:
            if chosen_reply is None:   # remember a concrete line to store
                chosen_reply = reply; mating = m1s[0]
        board.pop()
        if not ok: break
    board.pop()
    return (chosen_reply, mating) if ok and chosen_reply is not None else None

def random_position(max_plies):
    b = chess.Board()
    n = rng.randint(12, max_plies)
    for _ in range(n):
        ms = list(b.legal_moves)
        if not ms or b.is_game_over(): break
        # light bias toward captures/checks to reach sharp positions
        sharp = [m for m in ms if b.is_capture(m) or b.gives_check(m)]
        b.push(rng.choice(sharp if (sharp and rng.random()<0.5) else ms))
    return b

m1_targets, m2_targets = 10, 6
m1, m2 = [], []
t0 = time.time()
tries = 0
while (len(m1) < m1_targets or len(m2) < m2_targets) and time.time()-t0 < 120 and tries < 60000:
    tries += 1
    b = random_position(70)
    if b.is_game_over() or b.is_check():   # start from a quiet position, solver to move
        continue
    fen = b.fen()
    # mate in 1 (require a UNIQUE mating move for a clean puzzle)
    if len(m1) < m1_targets:
        mm = mate_in_1_moves(b)
        if len(mm) == 1:
            m1.append({"fen": fen, "line": [mm[0].uci()], "d": 1})
            continue
    # mate in 2 (require exactly one first move that forces mate)
    if len(m2) < m2_targets:
        forcing = []
        for m in b.legal_moves:
            res = forces_mate_in_2(b, m)
            if res: forcing.append((m, res))
            if len(forcing) > 1: break   # not unique -> skip for cleanliness
        if len(forcing) == 1:
            m, (reply, mating) = forcing[0]
            m2.append({"fen": fen, "line": [m.uci(), reply.uci(), mating.uci()], "d": 2})

puzzles = []
pid = 1
for p in m1:
    puzzles.append({"id": f"M1-{pid:02d}", "fen": p["fen"], "line": p["line"],
                    "rating": rng.randint(600, 1050), "themes": ["mate","mateIn1","oneMove"]})
    pid += 1
for p in m2:
    puzzles.append({"id": f"M2-{pid:02d}", "fen": p["fen"], "line": p["line"],
                    "rating": rng.randint(1250, 1750), "themes": ["mate","mateIn2"]})
    pid += 1

# ---- VERIFY every stored puzzle by replaying it ----
def verify(p):
    b = chess.Board(p["fen"])
    if b.is_game_over() or b.is_check():
        return False, "start not quiet"
    line = p["line"]
    # solver moves at even indices (0,2,...), opponent at odd
    for i, u in enumerate(line):
        mv = chess.Move.from_uci(u)
        if mv not in b.legal_moves:
            return False, f"illegal move {u} at {i}"
        b.push(mv)
    if not b.is_checkmate():
        return False, "line does not end in mate"
    return True, "ok"

verified = []
for p in puzzles:
    ok, why = verify(p)
    if ok: verified.append(p)
    else: print("DROP", p["id"], why)

print(f"tries={tries}  m1={len(m1)} m2={len(m2)}  verified={len(verified)}/{len(puzzles)}")
with open("/home/claude/coachboard/puzzles.json","w") as f:
    json.dump(verified, f)
print("sample:", json.dumps(verified[0]) if verified else "none")
print("ratings:", sorted(p["rating"] for p in verified))
