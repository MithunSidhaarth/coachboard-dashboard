import chess, random, time
rng=random.Random(42)
def m1(board):
    out=[]
    for m in board.legal_moves:
        board.push(m)
        if board.is_checkmate(): out.append(m)
        board.pop()
    return out
def randpos(n):
    b=chess.Board()
    for _ in range(rng.randint(14,n)):
        ms=list(b.legal_moves)
        if not ms or b.is_game_over(): break
        sharp=[m for m in ms if b.is_capture(m) or b.gives_check(m)]
        b.push(rng.choice(sharp if (sharp and rng.random()<0.5) else ms))
    return b
# opponent-first puzzle: FEN side = opponent; opp plays x; then solver has UNIQUE mate-in-1
rows=[]; t0=time.time(); tries=0
while len(rows)<3 and time.time()-t0<90 and tries<40000:
    tries+=1
    b=randpos(64)
    if b.is_game_over() or b.is_check(): continue
    fen=b.fen()
    # find an opponent move x after which solver has exactly one mate-in-1, and require x is the only such opp move for cleanliness
    good=[]
    for x in list(b.legal_moves):
        b.push(x)
        if not b.is_check() and not b.is_game_over():
            mm=m1(b)
            if len(mm)==1: good.append((x,mm[0]))
        b.pop()
        if len(good)>1: break
    if len(good)==1:
        x,m=good[0]
        rows.append((fen,[x.uci(),m.uci()]))
# verify + write CSV in Lichess format
import csv
hdr=["PuzzleId","FEN","Moves","Rating","RatingDeviation","Popularity","NbPlays","Themes","GameUrl","OpeningTags"]
with open("/home/claude/coachboard/csv_test.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(hdr)
    for i,(fen,line) in enumerate(rows):
        # verify: opp move legal, then solver mate
        b=chess.Board(fen); ok=True
        for u in line:
            mv=chess.Move.from_uci(u)
            if mv not in b.legal_moves: ok=False;break
            b.push(mv)
        assert ok and b.is_checkmate(), ("bad",fen,line)
        w.writerow([f"T{i:04d}",fen," ".join(line),900,70,95,1000,"mate mateIn1","https://lichess.org/x","" ])
print("csv rows:",len(rows),"tries:",tries)
print(open("/home/claude/coachboard/csv_test.csv").read())
