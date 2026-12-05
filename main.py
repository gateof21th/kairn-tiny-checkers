# Tiny checkers engine (English draughts), make.fun gauntlet: alpha-beta,
# transposition table, capture quiescence, fixed node cap, deterministic.
import json, os, urllib.request
U = os.environ["MAKEFUN_ENV_URL"]
RK = [i//4 for i in range(32)]
FL = [(i%4)*2 + (i//4)%2 for i in range(32)]
NM = ["abcdefgh"[FL[i]]+str(RK[i]+1) for i in range(32)]
K4 = (0,1,2,3)
DR = {1: (2,3), 3: (0,1), 2: K4, 4: K4}
def X(r, f):
  return r*4 + (f - (r & 1))//2 if 0<=r<8 and 0<=f<8 else -1
ST = [[X(RK[i]+dr, FL[i]+df) for dr,df in
  ((-1,-1), (-1,1), (1,-1), (1,1))] for i in range(32)]
JP = [[(ST[i][d], ST[ST[i][d]][d] if ST[i][d]>=0 else -1) for d in range(4)]
  for i in range(32)]
TR = {".":0, "b":1, "B":2, "w":3, "W":4}
A = (0,3,6,10,15,21,28,0)
CN = (0,2,4,6,6,4,2,0)
EV = [(0, 100+A[r]+CN[f]+(5 if r==0 else 0), 185+CN[f],
  -100-A[7-r]-CN[f]-(5 if r==7 else 0), -185-CN[f])
  for r,f in zip(RK, FL)]
def P(p, b):
  q = urllib.request.Request(U+p, data=json.dumps(b).encode(),
    headers={"content-type":"application/json"})
  return json.load(urllib.request.urlopen(q))
def J(b, i, p, path, acc):
  for d in DR[p]:
    m,l = JP[i][d]
    if l < 0 or b[l]:
      continue
    q=b[m]

    if not q or (q < 3) == (p < 3):
      continue
    cr = (p == 1 and l >= 28) or (p == 3 and l < 4)
    b[m] = b[i] = 0
    b[l] = p+1 if cr else p
    path.append(l)
    if cr:
      acc.append((tuple(path), list(b)))
    else:
      n=len(acc)
      J(b, l, b[l], path, acc)
      if len(acc) == n:
        acc.append((tuple(path), list(b)))
    path.pop()
    b[m], b[i], b[l] = q, p, 0
def M(b, s, mode=0):
  caps = []
  if mode != 2:
    for i, p in enumerate(b):
      if p and (p < 3) == s:
        J(b, i, p, [i], caps)
    if caps or mode == 1:
      return caps
  qui = []
  for i, p in enumerate(b):
    if p and (p < 3) == s:
      for d in DR[p]:
        j=ST[i][d]
        if j >= 0 and not b[j]:
          nb=list(b)
          nb[i]=0
          nb[j] = p+1 if (p==1 and j>=28) or (p==3 and j<4) else p
          qui.append(((i, j), nb))
  return qui
def ev(b):
  sc = n = 0
  for p, e in zip(b, EV):
    if p:
      sc+=e[p]
      n+=1
  return sc+sc//6 if n <= 14 else sc
TT = {}
nd=0
CAP = 9000
I = 10**7
class Out(Exception): pass
def tick():
  global nd; nd+=1
  if nd > CAP: raise Out
def Q(b, s, a, be):
  tick()
  ms=M(b,s,1)
  if not ms:
    if not M(b,s,2): return -I+1
    return ev(b) if s else -ev(b)
  v=-I
  for path, nb in ms:
    v=max(v,-Q(nb,not s,-be,-a))
    a=max(a,v)
    if a >= be:
      break
  return v
def S(b, s, d, a, be):
  tick()
  if d <= 0:
    return Q(b, s, a, be)
  k=bytes(b)+bytes([s])
  h=TT.get(k)
  if h and h[0] >= d:
    if h[2] == 0:
      return h[1]
    if h[2] == 1:
      a=max(a,h[1])
    else:
      be=min(be,h[1])
    if a >= be:
      return h[1]
  ms = M(b, s)
  if not ms:
    return -I+1
  if len(ms) > 2:
    ms.sort(key=lambda m: (m[0] != (h[3] if h else None),
      abs(RK[m[0][1]]-RK[m[0][0]])!=2))
  v,bp,a0=-I,None,a
  for path, nb in ms:
    v2=-S(nb,not s,d-1,-be,-a)
    if v2 > v:
      v,bp=v2,path
    a=max(a,v)
    if a >= be:
      break
  TT[k]=(d,v,0 if a0<v<be else 1 if v>a0 else 2,bp)
  return v
def pick(b, s, legal):
  global nd
  ms = M(b, s)
  if len(ms) == 1:
    return "".join(NM[i] for i in ms[0][0])
  nd=0
  best=ms[0][0]
  d=1
  try:
    while d <= 40:
      v=-I
      f = 1
      ms.sort(key=lambda m: m[0] != best)
      for path, nb in ms:
        if f:
          v2=-S(nb,not s,d-1,-I,I)
          f = 0
        else:
          v2=-S(nb,not s,d-1,-v-1,-v)
          if v2 > v:
            v2=-S(nb,not s,d-1,-I,-v)
        if v2 > v:
          v,best=v2,path
      d+=1
  except Out:
    pass
  mv="".join(NM[i] for i in best)
  return mv if mv in legal else legal[0]
while True:
  g=P("/game",{})
  if g["status"] == "done": break
  while g["status"] == "your_move":
    z=g["position"].split()
    g=P("/move", {"game":g["game"],"move":pick(
      [TR[c] for c in z[0]], z[1]=="b",g["legal_moves"])})
