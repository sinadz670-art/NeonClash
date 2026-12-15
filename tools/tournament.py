from neon_clash.game import Match,Rules
from neon_clash.ai import Bot
from collections import Counter
from time import perf_counter
import sys

def run(count):
    start=perf_counter(); ticks=0; wins=Counter(); draws=0
    for i in range(count):
        kinds=(i%6,(i+1+i//10%5)%6)
        m=Match(Rules(i%10,0,1,45,True,2,i+1),kinds)
        bots=[Bot(j,2,i+2) for j in range(2)]
        while m.phase!="done" and m.tick<4000:
            m.step([b(m) for b in bots])
        assert m.phase=="done"
        ticks+=m.tick
        if m.winner<0:draws+=1
        else:wins[kinds[m.winner]]+=1
        print(i,m.map.name,kinds,m.score,round(m.elapsed,2),[t.damage for t in m.players],[b.escapes for b in bots],flush=True)
    print(ticks,"ticks",round(perf_counter()-start,3),"seconds",wins,"draws",draws)

if __name__=="__main__":run(int(sys.argv[1]) if len(sys.argv)>1 else 30)

