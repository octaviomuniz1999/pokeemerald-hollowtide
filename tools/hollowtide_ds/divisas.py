#!/usr/bin/env python3
"""Pessoas e itens que surgem ou somem na tela quando o jogador cruza uma divisa de zona andando (24/12, defeito do
diretor: "o velho aparece do nada na troca de rota").

O HGSS so mantem carregados os objetos (NPC, treinador, item no chao) da zona do header em que o jogador esta. Para a
divisa nao se notar ele poe na zona vizinha uma COPIA do objeto: mesmo id, mesmo lugar, script 65535 (muda) e, no campo da
flag, o numero da zona do original. Ao cruzar a linha o jogo nao recria nada: o mesmo boneco troca de papel (copia <->
original), sem piscar. As regras do HGSS original (10 copias) estao em 0x0205E104 e 0x0205E1D0.

Este gerador acha, em cada divisa que se cruza a pe ou com Surf (tile livre P de um header -> tile livre vizinho Q de
outro, os dois alcancaveis), os objetos no alcance da camera de P ou de Q. Quem e visto dali tem de existir nas duas zonas:
entra como copia na zona que nao o tem, e o calculo repete ate nada mais surgir nem sumir (a copia de uma copia: tres zonas
que se tocam). Alcance da camera (medido no emulador, 23/12): 9 tiles para os lados, 10 para o norte, 7 para o sul; quem
anda soma o raio dele.

O jogo original nao olha flag nenhuma na copia, e nenhuma copia dele e de treinador. Em Lunia ha item, treinador e gente
que some pela historia, entao src/ht_divisas.c (no mesmo patch) completa: a copia leva a flag de sumico do original no
param2 e nao nasce com ela ligada; treinador so enxerga o jogador no papel de original.

Uso: divisas.py ROM.nds                lista o que surge ou some (0 = nenhuma divisa com defeito)
     divisas.py ROM.nds --gera HG      gera 0794-pessoas-nas-divisas.patch; HG = hg-engine montado pelo build.sh a
                                       partir do conteudo (com ou sem o 0794), ROM = a ROM dessa mesma build
Rodar de novo o --gera sempre que mudar lugar, flag ou zona de um objeto de fora (eventos_gba.py, lunia_cap1.txt): as copias
saem da ROM, nada aqui tem coordenada. Se o 0794 velho nao aplicar mais: tire-o da pasta, build, --gera, build de novo.
"""
import difflib, glob, json, os, re, shutil, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hgss_catalog import HDR
from land_data import Land
from matrix import Matrix

LADOS, NORTE, SUL = 9, 10, 7
VAZIO, COPIA = 208, 0xFFFF
NUNCA = "FLAG_GOT_TRAINER_CARD"        # ligada no comeco do jogo: NPC do HGSS que nao existe em Lunia
PATCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../hollowtide_ds/patches/content/0794-pessoas-nas-divisas.patch")


class Objeto:
    """Um objeto da tabela de eventos. zona = a zona do ORIGINAL (numa copia, o campo da flag)."""
    def __init__(self, zona, t):
        (self.id, self.gfx, self.mov, self.tipo, self.flag, self.script, self.dir), self.param = t[:7], list(t[7:10])
        self.rx, self.rz, self.x, self.z, self.y = t[10:15]
        self.copia = self.script == COPIA
        self.zona = self.flag if self.copia else zona
        self.some = self.param[2] if self.copia else self.flag          # flag que o esconde

    @property
    def chave(self):
        return (self.zona, self.id)


class Mundo:
    def __init__(self, rom_path):
        import ndspy.narc, ndspy.rom
        r = ndspy.rom.NintendoDSRom.fromFile(rom_path)
        a9 = r.loadArm9()
        sec = next(x for x in a9.sections if x.ramAddress <= HDR < x.ramAddress + len(x.data))
        self.hd, self.b = sec.data, HDR - sec.ramAddress
        self.evs = ndspy.narc.NARC(r.getFileByName("a/0/3/2")).files
        self.m = Matrix(ndspy.narc.NARC(r.getFileByName("a/0/4/1")).files[0])
        self.lands = ndspy.narc.NARC(r.getFileByName("a/0/6/5")).files
        self._perm, self._obj = {}, {}

    def header(self, x, z):
        cx, cz = x // 32, z // 32
        if not (0 <= cx < self.m.w and 0 <= cz < self.m.h):
            return None
        i = cz * self.m.w + cx
        if self.m.land[i] == VAZIO or self.m.land[i] >= len(self.lands) or self.m.headers[i] == 0xFFFF:
            return None
        return self.m.headers[i]

    def perm(self, x, z):
        c = (x // 32, z // 32)
        if c not in self._perm:
            self._perm[c] = Land(self.lands[self.m.land[c[1] * self.m.w + c[0]]]).perms
        return self._perm[c][(z % 32) * 32 + x % 32]

    def arquivo(self, h):
        return struct.unpack_from("<H", self.hd, self.b + 24 * h + 16)[0]

    def eventos(self, h):
        """(objetos, warps [(x, z)], tamanho do arquivo) da zona h."""
        if h not in self._obj:
            e = self.evs[self.arquivo(h)] if self.arquivo(h) < len(self.evs) else b"\0" * 16
            p = 4 + struct.unpack_from("<I", e, 0)[0] * 0x14
            n = struct.unpack_from("<I", e, p)[0]
            objs = [Objeto(h, struct.unpack_from("<7H3h2h2Hi", e, p + 4 + 0x20 * i)) for i in range(n)]
            p += 4 + 0x20 * n
            nw = struct.unpack_from("<I", e, p)[0]
            self._obj[h] = objs, [struct.unpack_from("<2H", e, p + 4 + 12 * i) for i in range(nw)], len(e)
        return self._obj[h]

    def objetos(self, h):
        return self.eventos(h)[0]


def livre(w, x, z):
    return w.header(x, z) is not None and not w.perm(x, z) & 0x8000


def alcancaveis(w, celulas):
    """Tiles de fora a que o jogador chega (a pe ou com Surf): enchente a partir da frente de cada porta dentro do desenho."""
    dentro = set(celulas)
    fila = []
    for h in {w.header(cx * 32, cz * 32) for cx, cz in celulas} - {None}:
        for x, z in w.eventos(h)[1]:
            if (x // 32, z // 32) in dentro:
                fila += [(x + i, z + j) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
    vistos = set()
    while fila:
        x, z = fila.pop()
        if (x, z) in vistos or (x // 32, z // 32) not in dentro or not livre(w, x, z):
            continue
        vistos.add((x, z))
        fila += [(x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)]
    return vistos


def ve(p, o):
    ax, az = max(o.rx, 0), max(o.rz, 0)
    return abs(o.x - p[0]) <= LADOS + ax and p[1] - NORTE - az <= o.z <= p[1] + SUL + az


def passagens(w, celulas):
    """{(zona a, zona b): [(P, Q)]} com P em a e Q em b, so um sentido (a < b)."""
    tiles, res = alcancaveis(w, celulas), {}
    for px, pz in tiles:
        a = w.header(px, pz)
        for q in ((px + 1, pz), (px - 1, pz), (px, pz + 1), (px, pz - 1)):
            if q in tiles and w.header(*q) != a:
                b = w.header(*q)
                res.setdefault((min(a, b), max(a, b)), set()).add(((px, pz), q) if a < b else (q, (px, pz)))
    return {k: sorted(v) for k, v in res.items()}


def a_mao(w, z, o, zonas):
    """Copia posta a mao, como outra pessoa, na zona vizinha (o Leon da Storm Trail, 17/12): o jogo apagava um e criava o
    outro, e ele piscava. O gerador poe a copia de verdade no lugar dela."""
    dono = w.header(o.x, o.z)
    return (not o.copia and dono != z and dono in zonas
            and any((x.gfx, x.x, x.z) == (o.gfx, o.x, o.z) and not x.copia for x in w.objetos(dono)))


def faltas(w, pas, copias=()):
    """[(zona que nao tem, objeto, zona vizinha, [(P, Q)])]: objetos que surgem ou somem ao cruzar (a, b). copias: as
    [(zona, objeto)] a mais que o gerador ja decidiu por."""
    mais = {}
    for z, o in copias:
        mais.setdefault(z, []).append(o)
    tem = {z: {o.chave: o for o in w.objetos(z) + mais.get(z, []) if o.some != NUNCA_N} for z in {z for k in pas for z in k}}
    out = []
    for (a, b), pq in sorted(pas.items()):
        for cheia, vazia in ((a, b), (b, a)):
            for k, o in sorted(tem[cheia].items()):
                if k not in tem[vazia] and k[0] != vazia:
                    vis = [(p, q) for p, q in pq if ve(p, o) or ve(q, o)]
                    if vis:
                        out.append((vazia, o, cheia, vis))
    return out


def flag_nunca(hg=None):
    """Numero da flag dos NPCs escondidos para sempre, lido do flags.inc quando ha hg-engine (padrao: o do HGSS)."""
    if hg:
        return int(re.search(NUNCA + r"\s*,\s*(\w+)", open(os.path.join(hg, "asm/include/flags.inc")).read()).group(1), 0)
    return 284


NUNCA_N = flag_nunca()


def completa(w, pas):
    """As copias que faltam, ate o ponto fixo: [(zona, objeto)]."""
    copias = []
    while True:
        f = faltas(w, pas, copias)
        if not f:
            return copias
        for zona, o, _, _ in f:
            if not any(z == zona and c.chave == o.chave for z, c in copias):
                copias.append((zona, o))


def diff(rel, old, new):
    out = []
    a = "a/" + rel if old else "/dev/null"
    for l in difflib.unified_diff(old.splitlines(True), new.splitlines(True), a, "b/" + rel):
        out.append(l if l.endswith("\n") else l + "\n\\ No newline at end of file\n")
    return "".join(out)


FONTE = """#include "config.h"
#include "types.h"
#include "script.h"
#include "message.h"

// Hollowtide (24/12, pessoas nas divisas de zona). GERADO por tools/hollowtide_ds/divisas.py (motivo e regra la).
// No HGSS a COPIA de um objeto da zona vizinha (script 0xFFFF, zona do original no campo da flag) nasce sempre, e falar com
// ela trava o jogo. Nas copias de Lunia param1 e o script do original e param2 e a flag que o esconde; aqui:
//  - a copia nao nasce com a flag ligada, e quem o original deixou de mostrar nao fica para tras como fantasma;
//  - a copia que passa a uma terceira zona e a mesma, nao uma segunda;
//  - ao trocar de papel o objeto troca tambem o tipo de treinador e os parametros: copia nao enxerga o jogador;
//  - falar com a copia por cima da linha roda o script do original, com os textos da zona dele.

struct HT_ObjEvent {        // 0x20 bytes, como no arquivo de eventos
    u16 id, gfx, movement, type, flag, script;
    s16 dir;
    u16 param[3];
    s16 rangeX, rangeZ;
    u16 x, z;
    s32 y;
};

struct HT_CreateWork {      // montado em 0x0205E9AC
    u32 mapId;
    s32 count, i;
    void *mgr;
    struct HT_ObjEvent *events;
};

#define HT_COPIA         0xFFFF
#define HT_HEAP_FIELD    11
#define HT_SCRIPT_GLOBAL 2000           // dali para cima (treinador 3xxx, item 7xxx) o script vale em qualquer zona
#define HT_ID_FALADO     200            // id livre em toda zona de fora (o seguidor e 253, o jogador 255)

#define FN(ret, addr, ...) ((ret LONG_CALL (*)(__VA_ARGS__))((addr) | 1))
#define Mgr_GetFieldSystem    FN(void *, 0x0205F1E4, void *)
#define Mgr_NextObject        FN(BOOL, 0x0205EEF4, void *, void **, s32 *, u32)
#define Mgr_CreateFromEvent   FN(void *, 0x0205E1D0, void *, struct HT_ObjEvent *, u32)
#define Obj_Delete            FN(void, 0x0205E3CC, void *)
#define Obj_GetID             FN(u32, 0x0205F24C, void *)
#define Obj_SetID             FN(void, 0x0205F248, void *, u32)
#define Obj_GetMap            FN(u32, 0x0205F254, void *)
#define Obj_SetMap            FN(void, 0x0205F250, void *, u32)
#define Obj_SetFlag           FN(void, 0x0205F270, void *, u32)
#define Obj_SetScript         FN(void, 0x0205F278, void *, u32)
#define Obj_SetTrainerType    FN(void, 0x0205F268, void *, u32)
#define Obj_SetParamN         FN(void, 0x0205F2D0, void *, s32, u32)
#define Obj_GetParamN         FN(s32, 0x0205F2F4, void *, u32)
#define Obj_IsCopy            FN(BOOL, 0x0205F7D4, void *)
#define Obj_SetCopy           FN(void, 0x0205F7B8, void *, BOOL)
#define Obj_GetOriginalMap    FN(u32, 0x0205F544, void *)
#define Field_FlagCheck       FN(BOOL, 0x020403FC, void *, u16)

// o objeto id da zona map que ja esta no campo, no papel de original ou de copia
static void *HT_FindObject(void *mgr, u32 id, u32 map)
{
    void *obj;
    s32 i = 0;

    while (Mgr_NextObject(mgr, &obj, &i, 1)) {
        if (Obj_GetID(obj) == id && (Obj_IsCopy(obj) ? Obj_GetOriginalMap(obj) : Obj_GetMap(obj)) == map)
            return obj;
    }
    return NULL;
}

// substitui 0x0205EA08: cria os objetos da zona que entra (warp ou divisa; na divisa os que ficam ja foram poupados)
void LONG_CALL HT_CreateZoneObjects(struct HT_CreateWork *work)
{
    void *fieldSystem = Mgr_GetFieldSystem(work->mgr);

    for (work->i = 0; work->i < work->count; work->i++) {
        struct HT_ObjEvent *ev = &work->events[work->i];
        BOOL copia = ev->script == HT_COPIA;
        void *obj = HT_FindObject(work->mgr, ev->id, copia ? ev->flag : work->mapId);

        if (Field_FlagCheck(fieldSystem, copia ? ev->param[2] : ev->flag)) {
            if (obj != NULL && (copia || Obj_IsCopy(obj)))
                Obj_Delete(obj);
        } else if (copia && obj != NULL && Obj_IsCopy(obj)) {
            Obj_SetMap(obj, work->mapId);
        } else {
            Mgr_CreateFromEvent(work->mgr, ev, work->mapId);        // novo, ou troca de papel (as duas funcoes abaixo)
        }
    }
    FN(void, 0x0201AB80, u32, void *)(HT_HEAP_FIELD, work->events);
    FN(void, 0x0201AB80, u32, void *)(HT_HEAP_FIELD, work);
}

static void HT_ChangeRole(void *obj, struct HT_ObjEvent *ev, u32 mapId, BOOL copia)
{
    Obj_SetCopy(obj, copia);
    Obj_SetMap(obj, mapId);
    Obj_SetScript(obj, ev->script);
    Obj_SetFlag(obj, ev->flag);
    Obj_SetTrainerType(obj, ev->type);
    for (u32 i = 0; i < NELEMS(ev->param); i++)
        Obj_SetParamN(obj, ev->param[i], i);
}

void LONG_CALL HT_CopyToOriginal(void *obj, struct HT_ObjEvent *ev, u32 mapId)      // substitui 0x0205F014
{
    HT_ChangeRole(obj, ev, mapId, FALSE);
}

void LONG_CALL HT_OriginalToCopy(void *obj, u32 mapId, struct HT_ObjEvent *ev)      // substitui 0x0205F058
{
    HT_ChangeRole(obj, ev, mapId, TRUE);
}

// substitui EventSet_Script (0x0203FE74): comeca o script do objeto, da placa ou do gatilho
void LONG_CALL HT_EventSet_Script(void *fieldSystem, u16 script, void *obj)
{
    void *env;

    if (obj != NULL && script == HT_COPIA) {
        if (!Obj_IsCopy(obj) || (script = Obj_GetParamN(obj, 1)) == 0)
            return;
        if (script >= HT_SCRIPT_GLOBAL) {       // item: some pelo id e liga a flag dele; treinador: o numero sai do script
            Obj_SetCopy(obj, FALSE);
            Obj_SetID(obj, HT_ID_FALADO + Obj_GetID(obj));
            Obj_SetScript(obj, script);
            Obj_SetFlag(obj, Obj_GetParamN(obj, 2));
        }
    }
    env = FN(void *, 0x0204001C, void)();
    FN(void, 0x0204005C, void *, void *, u16, void *, u32)(fieldSystem, env, script, obj, 0);
    FN(void, 0x020504F0, void *, u32, void *)(fieldSystem, 0x0203FF45, env);
}

// substitui 0x0204018C: scripts e textos da zona; falando com uma copia, os da zona do original
void LONG_CALL HT_LoadZoneScripts(u8 *fieldSystem, u8 *ctx)
{
    u32 map = **(u32 **)(fieldSystem + 0x20);
    void *task = *(void **)(fieldSystem + 0x10);
    u8 *env = task != NULL ? FN(u8 *, 0x02050650, void *)(task) : NULL;

    if (env != NULL && *(u32 *)env == *(u32 *)0x02040040) {         // a marca do ambiente de script
        void *obj = *(void **)(env + 0x2C);
        if (obj != NULL && Obj_IsCopy(obj))
            map = Obj_GetOriginalMap(obj);
    }
    *(void **)(ctx + 0x7C) = FN(void *, 0x02040358, u32)(map);
    *(MsgData **)(ctx + 0x78) = NewMsgDataFromNarc(MSGDATA_LOAD_LAZY, 27, FN(u32, 0x0204036C, u32)(map), HT_HEAP_FIELD);
}
"""
GANCHOS = """
# Hollowtide (pessoas nas divisas de zona): copias com flag de sumico, treinador e fala (src/ht_divisas.c)
arm9 HT_CreateZoneObjects 0205EA08 1
arm9 HT_CopyToOriginal 0205F014 3
arm9 HT_OriginalToCopy 0205F058 3
arm9 HT_EventSet_Script 0203FE74 3
arm9 HT_LoadZoneScripts 0204018C 2
"""


def nomes(hg, arq, pre):
    t = open(os.path.join(hg, "asm/include", arq)).read()
    return {int(v, 0): k for k, v in re.findall(r"\.equ\s+(%s\w+)\s*,\s*(0x[0-9A-Fa-f]+|\d+)\b" % pre, t)}


def gera(w, pas, hg):
    """0794: as copias no fim da lista de objetos de cada zona, mais o gancho. As copias de uma geracao anterior saem antes."""
    zonas = {z for k in pas for z in k}
    novas = {}
    for z in zonas:                                         # as copias do 0794 anterior nao contam
        w.eventos(z)[0][:] = [o for o in w.objetos(z) if not (o.copia and o.param[1]) and not a_mao(w, z, o, zonas)]
    for z, o in completa(w, pas):
        novas.setdefault(z, []).append(o)
    mapa, flag = nomes(hg, "maps.inc", "MAP_"), nomes(hg, "flags.inc", "FLAG_")
    cab, partes = ["Hollowtide (24/12): pessoas e itens nas divisas de zona. GERADO por tools/hollowtide_ds/divisas.py --gera.",
                   "copia em <- original (id, lugar, flag que esconde)"], []
    sem = tempfile.mkdtemp()                                # os arquivos como estao sem o 0794
    arqs = {z: os.path.relpath(glob.glob(os.path.join(hg, f"data/eventdata/zone_event/{w.arquivo(z):03d}_*.json"))[0], hg) for z in zonas}
    for rel in [*arqs.values(), "hooks"]:
        os.makedirs(os.path.dirname(os.path.join(sem, rel)), exist_ok=True); shutil.copy(os.path.join(hg, rel), os.path.join(sem, rel))
    if os.path.exists(os.path.join(hg, "src/ht_divisas.c")):
        os.makedirs(os.path.join(sem, "src")); shutil.copy(os.path.join(hg, "src/ht_divisas.c"), os.path.join(sem, "src"))
        ganchos = open(os.path.join(sem, "hooks")).read().split(GANCHOS)         # os ganchos dos patches seguintes (0795) vem depois
        assert len(ganchos) == 2, "hooks sem o bloco do 0794"
        open(os.path.join(sem, "hooks"), "w").write(ganchos[0] + GANCHOS)
        subprocess.run(["patch", "-s", "-R", "-p1", "--binary", "-d", sem, "-i", os.path.abspath(PATCH)], check=True)
    texto = {z: open(os.path.join(sem, rel)).read() for z, rel in arqs.items()}
    lista = {z: json.loads(t)["object_events"] for z, t in texto.items()}
    for z in sorted(zonas):
        rel, old = arqs[z], texto[z]
        fim, limpo = "\n" if old.endswith("\n") else "", json.loads(old)
        objs = limpo["object_events"]
        for o in novas.get(z, []):
            src, = [e for e in lista[o.zona] if (e["x"], e["z"]) == (o.x, o.z) and e["script"] != COPIA]
            posta = [e for e in objs if (e["x"], e["z"], e["graphics_id"]) == (o.x, o.z, src["graphics_id"])]     # a_mao()
            for e in posta:
                objs.remove(e)
            objs.append({
                "id": o.id, "graphics_id": src["graphics_id"], "movement_type": src["movement_type"], "trainer_type": 0,
                "hidden_flag": o.zona, "script": COPIA, "initial_dir": src["initial_dir"], "param0": 0, "param1": o.script,
                "param2": o.flag, "movement_range_x": src["movement_range_x"], "movement_range_z": src["movement_range_z"],
                "x": o.x, "z": o.z, "y": src["y"]})
            cab.append(f"  {mapa[z]} <- {mapa[o.zona]} {o.id} {src['graphics_id']} ({o.x},{o.z}) {flag[o.flag] if o.flag else '-'}"
                       + (" (no lugar da posta a mao)" if posta else ""))
        n = len(limpo["object_events"])
        assert n <= 60, (mapa[z], n, "objetos demais (o jogo tem 64 lugares)")
        new = json.dumps(limpo, indent=2, ensure_ascii=False) + fim
        if new != old:
            partes.append(diff(rel, old, new))
    old = open(os.path.join(sem, "hooks")).read()
    shutil.rmtree(sem)
    old += "" if old.endswith("\n") else "\n"
    partes += [diff("hooks", old, old + GANCHOS), diff("src/ht_divisas.c", "", FONTE)]
    open(PATCH, "w").write("\n".join(cab) + "\n" + "".join(partes))
    print(f"{sum(map(len, novas.values()))} copias em {len(novas)} zonas -> {os.path.relpath(PATCH)}")
    return 0


def main(argv):
    import lunia_mundo as L
    w = Mundo(argv[0])
    pas = passagens(w, L.CELLS)
    if "--gera" in argv:
        return gera(w, pas, argv[argv.index("--gera") + 1])
    f = faltas(w, pas)
    for zona, o, vizinha, vis in f:
        print(f"zona {zona:3} sem {o.zona}:{o.id} gfx {o.gfx} tipo {o.tipo} script {o.script} flag {o.some} em ({o.x},{o.z}), "
              f"visto ao cruzar para {vizinha}: {len(vis)} passagens, ex. {vis[0]}")
    print(f"{len({o.chave for _, o, _, _ in f})} objetos surgem ou somem em {len(pas)} divisas")
    print("RESULTADO pessoas nas divisas:", "ok" if not f else "FALHOU")
    return len(f)


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1:]) else 0)
