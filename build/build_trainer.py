import json
tpl=open("/home/claude/trainer/index.src.html").read()
chessjs=open("/home/claude/chessdl/node_modules/chess.js/chess.js").read()
chessjs=chessjs.replace("export const ","const ")+"\n;window.Chess=Chess;\n"
puzzles=open("/home/claude/coachboard/puzzles.json").read()
assert "/*__CHESSJS__*/" in tpl and "/*__BUILTIN__*/[]" in tpl
out=tpl.replace("/*__CHESSJS__*/", chessjs).replace("/*__BUILTIN__*/[]", puzzles)
open("/home/claude/trainer/index.html","w").write(out)
print("built:", len(out), "bytes")
