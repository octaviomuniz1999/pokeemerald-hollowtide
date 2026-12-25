#!/usr/bin/env python3
"""Cobertura das construcoes (a/0/4/0 do HeartGold) por tile, para a regra de bloqueio dos predios do gba2grade.py.

(23/12, diretor: "block invisivel" ao lado dos predios; testador: o jogador some atras dos predios de Ferralia e da
Passway) O bloqueio de uma construcao segue o modelo que se ve, como no HeartGold (medido nos blocos originais: os tiles
debaixo do modelo sao bloqueados e o jogador quase nunca fica todo tapado atras de um predio, 1 em 30):
  - base: tile cujo centro fica dentro do contorno das paredes no chao (vertices ate 0,25 tile de altura), e tile com
    parte baixa do modelo (balcao, mureta, cercado, degrau da frente) que o HeartGold bloqueia onde usa esse modelo;
  - escondido: tile onde menos de 35% do boneco inteiro aparece, pela projecao da malha na camera do campo. (24/12, testador:
    a regra media so o bone, com corte de 15%, e o jogador sumia em 43 tiles.)
Grava cobertura_construcoes.json, que o gba2grade.py le (o conversor nao abre a ROM): so listas de tiles, por modelo e
fase do ponto do objeto dentro do tile, e por desnivel do chao do jogador em relacao ao da construcao. Rodar de novo
quando entrar construcao, modelo ou posicao nova em CONSTRUCOES (o gba2grade para e avisa se faltar).
Uso: perfis_construcoes.py ROM_HEARTGOLD
"""
import json, math, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import nsbmd

SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cobertura_construcoes.json")
# camera do campo, medida em 120 pontos atras de predios no emulador (erro medio 2,6%)
CAM_ANG, CAM_DIST, CAM_DY = 49.25, 39.4, -0.15
# silhueta do jogador parado, de frente: linha da tela (pixels a partir do centro) -> primeira e ultima coluna
CORPO = {-20: (-7, 3), -19: (-7, 5), -18: (-7, 6), -17: (-8, 6), -16: (-8, 7), -15: (-8, 7), -14: (-8, 8), -13: (-7, 7),
         -12: (-8, 8), -11: (-8, 8), -10: (-8, 8), -9: (-7, 7), -8: (-6, 6), -7: (-5, 5), -6: (-5, 5), -5: (-6, 6),
         -4: (-7, 7), -3: (-8, 8), -2: (-8, 8), -1: (-7, 7), 0: (-5, 5), 1: (-5, 5)}
BASE_Y = 0.25              # pe das paredes: vertices ate esta altura...
PAREDE_MIN = 0.75          # ...de faces verticais com pelo menos esta altura (paredes, nao degraus)
# com menos de 35% do corpo aparecendo na tela o jogador "some" (36: 1 de folga). Vale a medida do emulador
# (visto_no_emulador.json, 438 tiles); onde nao ha medida, a projecao, que perto da borda da uns 4 pontos a mais
A_VISTA_MIN, FOLGA = 36, 4
VISTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "visto_no_emulador.json")
DESNIVEIS = range(-6, 7)


def quebra(pr,n):
    if pr==0: return [(i,i+1,i+2) for i in range(0,n-2,3)]
    if pr==1: return [t for i in range(0,n-3,4) for t in ((i,i+1,i+2),(i,i+2,i+3))]
    if pr==2: return [(i,i+1,i+2) for i in range(n-2)]
    return [t for i in range(0,n-3,2) for t in ((i,i+1,i+3),(i,i+3,i+2))]


def nos(b,m,info_end):
    """matriz local de cada no (NNS G3D node info)."""
    base=m+0x40
    names,data,_=nsbmd.read_dict(b,base)
    out=[]
    for d in data:
        o=base+struct.unpack_from("<I",d)[0]
        fl,r00=struct.unpack_from("<Hh",b,o); p=o+4
        T=np.zeros(3); R=np.eye(3); Sc=np.ones(3)
        if not fl&1: T=np.array(struct.unpack_from("<3i",b,p))/4096; p+=12
        if not fl&2:
            if fl&8:
                A,B=struct.unpack_from("<2h",b,p); p+=4; A/=4096; B/=4096
                pv=(fl>>4)&15; one=-1. if fl&0x100 else 1.; r,c=pv//3,pv%3
                rs=[i for i in range(3) if i!=r]; cs=[i for i in range(3) if i!=c]
                R=np.zeros((3,3)); R[r,c]=one; R[rs[0],cs[0]]=A; R[rs[0],cs[1]]=B
                R[rs[1],cs[0]]=-B if fl&0x200 else B; R[rs[1],cs[1]]=-A if fl&0x400 else A
            else:
                q=struct.unpack_from("<8h",b,p); p+=16; R=np.array([r00,*q]).reshape(3,3)/4096
        if not fl&4: Sc=np.array(struct.unpack_from("<3i",b,p))/4096; p+=24
        M=np.eye(4); M[:3,:3]=np.diag(Sc)@R; M[3,:3]=T        # vetor linha
        out.append(M)
    return names,out


def modelo(b,terreno):
    """[(nome_mat, tex, pal, alfa, rep, flip, V[nv,5], T[nt,3])] em tiles, + nomes."""
    b=bytes(b); nb=struct.unpack_from("<H",b,14)[0]
    offs=[struct.unpack_from("<I",b,16+4*k)[0] for k in range(nb)]
    mdl0=next(o for o in offs if b[o:o+4]==b"MDL0")
    _,dt,_=nsbmd.read_dict(b,mdl0+8); m=mdl0+struct.unpack_from("<I",dt[0])[0]
    _,osbc,omat,oshp,_=struct.unpack_from("<5I",b,m)
    ps=struct.unpack_from("<i",b,m+20+8)[0]/4096
    mb=m+omat; mats,tex,pal=nsbmd.read_materials(b,mb)
    mi=[]
    for k,(n,d) in enumerate(mats):
        tn=next((t for t,i,_ in tex if k in i),None); pn=next((t for t,i,_ in pal if k in i),None)
        pa=struct.unpack_from("<I",d,12)[0]; tip=struct.unpack_from("<I",d,20)[0]
        a=((pa>>16)&31)/31 or 1.0
        mi.append((n,tn,pn,a+10*((pa>>6)&3),((tip>>16)&1,(tip>>17)&1),((tip>>18)&1,(tip>>19)&1)))   # alfa + 10*faces (1 so verso, 2 so frente, 3 as duas)
    _,sd,_=nsbmd.read_dict(b,m+oshp); dls=[]
    for d in sd:
        h=m+oshp+struct.unpack_from("<I",d)[0]; o,n=struct.unpack_from("<II",b,h+8); dls.append(b[h+o:h+o+n])
    _,loc=nos(b,m,0)
    sbc=b[m+osbc:m+omat]; i=0; pilha={}; cur=np.eye(4); mat=0; out=[]; vis=True; sc=1.
    while i<len(sbc):
        op=sbc[i]; o=op&0x1F; f=op>>5
        if o==1: break
        if o==0: i+=1
        elif o==2: vis=bool(sbc[i+2]&1); i+=3
        elif o==3: cur=pilha.get(sbc[i+1],np.eye(4)); i+=2
        elif o==4: mat=sbc[i+1]; i+=2
        elif o==5:
            s=sbc[i+1]; i+=2
            if not vis: continue
            V=[];T=[]; M=cur; Msc=sc; pos=[0,0,0]; uv=(0,0); st=None; prim=0
            for c,p in nsbmd.decode_dl(dls[s]):
                if c==0x14: M=pilha.get(p[0]&31,cur)
                elif c==0x1B: Msc=sc
                elif c==0x40: st=len(V); prim=p[0]&3
                elif c==0x41:
                    if st is not None: T+=[(st+x,st+y,st+z) for x,y,z in quebra(prim,len(V)-st)]
                    st=None
                elif c==0x22: uv=(nsbmd.s(p[0],16)/16,nsbmd.s(p[0]>>16,16)/16)
                elif 0x23<=c<=0x28:
                    S_=nsbmd.s
                    if c==0x23: pos=[S_(p[0],16),S_(p[0]>>16,16),S_(p[1],16)]
                    elif c==0x24: pos=[S_(p[0],10)<<6,S_(p[0]>>10,10)<<6,S_(p[0]>>20,10)<<6]
                    elif c==0x25: pos=[S_(p[0],16),S_(p[0]>>16,16),pos[2]]
                    elif c==0x26: pos=[S_(p[0],16),pos[1],S_(p[0]>>16,16)]
                    elif c==0x27: pos=[pos[0],S_(p[0],16),S_(p[0]>>16,16)]
                    else: pos=[pos[0]+S_(p[0],10),pos[1]+S_(p[0]>>10,10),pos[2]+S_(p[0]>>20,10)]
                    q=np.array([pos[0]/4096*Msc,pos[1]/4096*Msc,pos[2]/4096*Msc,1.])@M
                    V.append((q[0]/16,q[1]/16,q[2]/16,*uv))
            if T: out.append((*mi[mat],np.array(V),np.array(T)))
        elif o==6:
            nid,par=sbc[i+1],sbc[i+2]; j=i+4; sv=None
            if f&1: sv=sbc[j]; j+=1
            if f&2: cur=pilha.get(sbc[j],np.eye(4)); j+=1
            cur=loc[nid]@cur
            if sv is not None: pilha[sv]=cur
            i=j
        elif o in(7,8): i+=2+(f&1)+((f>>1)&1)
        elif o==9: i+=3+3*sbc[i+2]
        elif o==0xA: i+=9
        elif o==0xB: sc=1. if f&1 else ps; i+=1
        elif o in(0xC,0xD): i+=3
        else: i+=1
    return out


def _hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


class Perfil:
    def __init__(self, tris):
        T = np.array(tris, float); T = T[T[..., 1].min(1) < 0.6]
        V = np.concatenate([T.reshape(-1, 3), T.mean(1)] + [(T[:, a] + T[:, b]) / 2 for a, b in ((0, 1), (1, 2), (0, 2))])
        self.pontos_baixos = V[(V[:, 1] > 0.2) & (V[:, 1] < 1.6)]
        self.T = np.array(tris, float)                    # (n, 3, 3): x, y, z em tiles a partir do ponto do objeto
        base = []                                         # pe das paredes: faces verticais altas que tocam o chao
        for t in tris:                                    # (degrau, capacho e sombra no chao nao contam)
            a, b, c = (np.array(v, float) for v in t)
            n = np.cross(b - a, c - a); nl = np.linalg.norm(n)
            ys = [v[1] for v in t]
            if nl < 1e-9 or abs(n[1]) / nl > 0.3 or max(ys) - min(ys) < PAREDE_MIN or min(ys) > BASE_Y:
                continue
            base += [(round(v[0], 3), round(v[2], 3)) for v in t if v[1] <= BASE_Y]
        self.contorno = _hull(base)
        W = self.T
        self.xmin, self.xmax = W[..., 0].min(), W[..., 0].max()
        self.zmin, self.zmax = W[..., 2].min(), W[..., 2].max()

    def na_base(self, dx, dz):
        """o ponto (dx, dz), relativo ao objeto, fica dentro do contorno das paredes no chao?"""
        P = self.contorno
        if len(P) < 3:
            return False
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            if (b[0] - a[0]) * (dz - a[1]) - (b[1] - a[1]) * (dx - a[0]) < -1e-9:
                return False
        return True

    def a_vista(self, dx, dz, dy=0.0):
        """% do corpo do jogador que aparece, com o centro do tile em (dx, dz) relativo ao objeto e o chao dy acima do dele:
        projecao em perspectiva da malha, com a camera do campo centrada no jogador"""
        if not (self.xmin - 0.8 <= dx <= self.xmax + 0.8) or dz > self.zmax + 0.5 or dz < self.zmin - 10:
            return 100
        a = math.radians(CAM_ANG); sa, ca = math.sin(a), math.cos(a)
        x, y, z = self.T[..., 0] - dx, self.T[..., 1] - dy - CAM_DY, self.T[..., 2] - dz
        prof = CAM_DIST - (z * ca + y * sa); w = 16 * CAM_DIST / np.maximum(prof, 1)
        X, Y = x * w, (z * sa - y * ca) * w                                   # pixels a partir do centro da tela
        ok = (X.max(1) > -10) & (X.min(1) < 10) & (Y.max(1) > -22) & (Y.min(1) < 4)
        X, Y, prof = X[ok], Y[ok], prof[ok]
        den = (Y[:, 1] - Y[:, 2]) * (X[:, 0] - X[:, 2]) + (X[:, 2] - X[:, 1]) * (Y[:, 0] - Y[:, 2])
        ok = np.abs(den) > 1e-9
        X, Y, prof, den = X[ok], Y[ok], prof[ok], den[ok]
        if not len(den):
            return 100
        P = np.array([(px + 0.5, py + 0.5) for py, (a0, a1) in CORPO.items() for px in range(a0 + py % 2, a1 + 1, 2)])
        px, py = P[:, :1], P[:, 1:]
        l0 = ((Y[:, 1] - Y[:, 2]) * (px - X[:, 2]) + (X[:, 2] - X[:, 1]) * (py - Y[:, 2])) / den
        l1 = ((Y[:, 2] - Y[:, 0]) * (px - X[:, 2]) + (X[:, 0] - X[:, 2]) * (py - Y[:, 2])) / den
        l2 = 1 - l0 - l1
        d = l0 * prof[:, 0] + l1 * prof[:, 1] + l2 * prof[:, 2]
        coberto = ((l0 >= 0) & (l1 >= 0) & (l2 >= 0) & (d < CAM_DIST - 0.6)).any(1)
        return int(round(100 * (1 - coberto.mean())))


def triangulos(b):
    """malha do modelo em tiles, sem a sombra no chao (materiais *kage*)"""
    out = []
    for nome, _, _, _, _, _, V, T in modelo(b, False):
        if "kage" not in nome:
            out += [V[list(t)][:, :3].tolist() for t in T]
    return out


def colisao_oficial(r, B, modelos):
    """{modelo: [(dx, dz, bloqueado)]}: colisao do HeartGold em volta de cada uso do modelo no mundo (matriz 0), do centro
    do tile ao ponto do objeto"""
    import ndspy.narc
    from land_data import Land
    from matrix import Matrix
    m0 = Matrix(ndspy.narc.NARC(r.getFileByName("a/0/4/1")).files[0]); F = ndspy.narc.NARC(r.getFileByName("a/0/6/5")).files
    lands, out = {}, {m: [] for m in modelos}
    def land(cx, cz):
        b = m0.land[cz * m0.w + cx] if 0 <= cx < m0.w and 0 <= cz < m0.h else 0xFFFF
        if b != 0xFFFF and b not in lands:
            lands[b] = Land(bytes(F[b]))
        return lands.get(b)
    vistos = set()
    for cz in range(m0.h):
        for cx in range(m0.w):
            b = m0.land[cz * m0.w + cx]; l = land(cx, cz)
            if not l or b in vistos:
                continue
            vistos.add(b)
            for o in l.objs:
                m, x, _, z = Land.describe(o)
                if m not in out:
                    continue
                X, Z = cx * 32 + x, cz * 32 + z
                for tz in range(int(Z) - 5, int(Z) + 6):
                    for tx in range(int(X) - 7, int(X) + 8):
                        t = land(tx // 32, tz // 32)
                        if t:
                            out[m].append((tx + 0.5 - X, tz + 0.5 - Z, t.perms[(tz % 32) * 32 + tx % 32] >> 15))
    return out


def parte_baixa(p, oficial, dx, dz):
    """tile (centro em dx, dz) com geometria entre 0,2 e 1,6 de altura que o HeartGold bloqueia nesse lugar do modelo"""
    V = p.pontos_baixos
    if ((abs(V[:, 0] - dx) < 0.4) & (abs(V[:, 2] - dz) < 0.4)).sum() < 4:
        return False
    u = [b for x, z, b in oficial if abs(x - dx) <= 0.5 and abs(z - dz) <= 0.5]
    return bool(u) and sum(u) / len(u) >= 0.7


def fase(X, Z):
    """chave da posicao do objeto dentro do tile"""
    return f"{round(X % 1, 3):g}:{round(Z % 1, 3):g}"


def main(rom_path):
    import ndspy.narc, ndspy.rom
    import gba2grade
    r = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    B = ndspy.narc.NARC(r.getFileByName("a/0/4/0")).files
    usos = sorted({(c["modelo"], fase(*gba2grade.ponto_do_objeto(c))) for l in gba2grade.CONSTRUCOES.values() for c in l
                   if c["modelo"] is not None})
    P, out = {}, {}
    with open(VISTO) as a:
        visto = {k: v for k, v in json.load(a).items() if k[0] != "_"}
    oficial = colisao_oficial(r, B, {m for m, _ in usos})
    for m, f in usos:
        p = P.setdefault(m, None) or Perfil(triangulos(B[m])); P[m] = p
        fx, fz = map(float, f.split(":"))
        xs = range(int(p.xmin) - 2, int(p.xmax) + 3); zs = range(int(p.zmin) - 11, int(p.zmax) + 3)
        q = {"base": [[x, z] for z in zs for x in xs if p.na_base(x + 0.5 - fx, z + 0.5 - fz)
                      or parte_baixa(p, oficial[m], x + 0.5 - fx, z + 0.5 - fz)]}
        for dy in DESNIVEIS:
            med = {(x, z): v for x, z, v in visto.get(f"{m}:{f}", {}).get(str(dy), ())}
            q[str(dy)] = [[x, z, v] for z in zs for x in xs for v in [med.get((x, z), max(0, p.a_vista(x + 0.5 - fx, z + 0.5 - fz, dy) - FOLGA))]
                          if v < A_VISTA_MIN]
        out[f"{m}:{f}"] = q
    with open(SAIDA, "w") as a:
        a.write("{\n" + ",\n".join(json.dumps(k) + ": " + json.dumps(v, separators=(",", ":")) for k, v in out.items()) + "\n}\n")
    print(f"perfis_construcoes: {len(P)} modelos, {len(out)} posicoes -> {SAIDA} ({os.path.getsize(SAIDA)} bytes)")


if __name__ == "__main__":
    main(sys.argv[1])
