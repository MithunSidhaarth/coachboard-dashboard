import chess, random, json, time
rng=random.Random(123)
def m1(b):
    out=[]
    for m in b.legal_moves:
        b.push(m)
        if b.is_checkmate(): out.append(m)
        b.pop()
    return out
def forces_m2(b,m1mv):
    b.push(m1mv)
    if b.is_checkmate() or not list(b.legal_moves): b.pop(); return None
    chosen=None;mate=None;ok=True
    for r in b.legal_moves:
        b.push(r); ms=m1(b)
        if not ms: ok=False
        elif chosen is None: chosen=r;mate=ms[0]
        b.pop()
        if not ok: break
    b.pop()
    return (chosen,mate) if ok and chosen else None

def play_to_quiet(maxply):
    b=chess.Board(); sans=[]
    n=rng.randint(16,maxply)
    for _ in range(n):
        ms=list(b.legal_moves)
        if not ms or b.is_game_over(): break
        sharp=[m for m in ms if b.is_capture(m) or b.gives_check(m)]
        mv=rng.choice(sharp if (sharp and rng.random()<0.5) else ms)
        sans.append(b.san(mv)); b.push(mv)
    return b,sans

mocks=[]; t0=time.time(); tries=0
want=4
while len(mocks)<want and time.time()-t0<120 and tries<40000:
    tries+=1
    b,sans=play_to_quiet(60)
    if b.is_game_over() or b.is_check(): continue
    # mate in 1 (unique)
    mm=m1(b)
    if len(mm)==1:
        sol=[mm[0].uci()]
        mocks.append({"id":f"mock1_{len(mocks)}","pgn":" ".join(sans),"initialPly":len(sans),
                      "solution":sol,"rating":rng.randint(800,1200),"themes":["mate","mateIn1"],
                      "fen0":b.fen().split()[0],"turn":b.fen().split()[1]})
        continue
    # mate in 2 (unique first move) - occasionally
    if rng.random()<0.5:
        forcing=[]
        for m in b.legal_moves:
            r=forces_m2(b,m)
            if r: forcing.append((m,r))
            if len(forcing)>1: break
        if len(forcing)==1:
            m,(reply,mate)=forcing[0]
            sol=[m.uci(),reply.uci(),mate.uci()]
            mocks.append({"id":f"mock2_{len(mocks)}","pgn":" ".join(sans),"initialPly":len(sans),
                          "solution":sol,"rating":rng.randint(1300,1700),"themes":["mate","mateIn2"],
                          "fen0":b.fen().split()[0],"turn":b.fen().split()[1]})

# wrap each in Lichess-API shape
api=[{"game":{"id":"g"+str(i),"pgn":mk["pgn"]},
      "puzzle":{"id":mk["id"],"rating":mk["rating"],"initialPly":mk["initialPly"],
                "solution":mk["solution"],"themes":mk["themes"]},
      "_expect":{"fen0":mk["fen0"],"turn":mk["turn"],"solution":mk["solution"]}} for i,mk in enumerate(mocks)]
json.dump(api, open("/home/claude/trainer/mock_api.json","w"))
print("mocks:",len(api),"tries:",tries)
for a in api: print(a["puzzle"]["id"], "ply",a["puzzle"]["initialPly"], "sol",a["puzzle"]["solution"], "turn",a["_expect"]["turn"])
