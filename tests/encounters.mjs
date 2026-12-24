// Headless rollouts of the real update loop. From repo root run
// node tests/encounters.mjs [number of seeds] [current or a local git revision].
import {readFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
const count=Number(process.argv[2]||20), revision=process.argv[3]||'current'
const html=revision==='current'?readFileSync('index.html','utf8'):
  execFileSync('git',['show',revision+':index.html'],{encoding:'utf8'})
const handlers={},listen=(k,f)=>handlers[k]=f
const noop=()=>{},canvas={addEventListener:listen}
const stubs={Math:Object.create(Math),addEventListener:listen,location:{},history:{replaceState:noop},
  document:{addEventListener:listen,pointerLockElement:canvas,createElement:()=>({})},
  c:canvas,gl:{createBuffer:noop,texImage2D:noop},U:noop,$:()=>({style:{},append:noop}),handlers}
const start=html.indexOf('// ---------- seeded rng'),end=html.indexOf('// debug hooks')
if(start<0||end<=start)throw Error('Game boundaries changed')
const play=new Function(...Object.keys(stubs),html.match(/const N=\d+,DEPTH=\d+;/)[0]+
  html.slice(start,end)+'\nmesh=()=>{};return '+drive.toString())(...Object.values(stubs))

function drive(name,build,rush){
  const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a)),dt=.05
  setSeed(name);Math.random=rng(seed+19)
  for(const key in K)K[key]=0
  begin()
  let f=0,dest,nav,stamp=0,bossStart=null
  const bosses={},starts=[]
  for(let i=0;;i++){
    if(state==='choose'){
      const key=build[floor/3-1]
      handlers.keydown({key,code:'Digit'+key});handlers.keyup({code:'Digit'+key})
    }
    if(state!=='play'||i-stamp>2000){
      return {name,build,rush,state:state==='play'?'timeout':state,floor,hp,kills,
        seconds:i*dt,starts,bosses}
    }
    if(f!==floor){
      f=floor;stamp=i;dest=(pl.z|0)*N+(pl.x|0);nav=bfs(exit.cx,exit.cz);starts.push(hp)
    }
    if(guardian?.on&&bossStart===null)bossStart=i
    const dx=()=>dest%N+.5-pl.x,dz=()=>(dest/N|0)+.5-pl.z
    if(Math.hypot(dx(),dz())<.15&&nav[dest])dest+=[1,-1,N,-N].find(k=>nav[dest+k]===nav[dest]-1)
    let nearest,range=10
    for(const e of enemies){
      const d=Math.hypot(e.x-pl.x,e.z-pl.z)
      if(d<range&&los(e.x,e.z,pl.x,pl.z)){range=d;nearest=e}
    }
    const walk=Math.atan2(dx(),-dz())
    let aim=walk
    if(nearest){
      aim=Math.atan2(nearest.x-pl.x,pl.z-nearest.z)
      if(nearest.t===1&&nearest.court!==1&&nearest.on&&range>1)aim-=nearest.sd*.08
    }
    handlers.mousemove({movementX:Math.round(Math.max(-.48,Math.min(.48,wrap(aim-ya)))/.0038)})
    K.Space=!!nearest&&Math.abs(wrap(aim-ya))<.06
    const go=(!nearest||rush||range>6.5||i-stamp>1100)&&Math.hypot(dx(),dz())>.1
    const dir=Math.round(wrap(walk-ya)*4/Math.PI)
    K.KeyW=go&&Math.abs(dir)<=1;K.KeyS=go&&Math.abs(dir)>=3
    K.KeyD=go&&dir>=1&&dir<=3;K.KeyA=go&&dir<=-1&&dir>=-3
    const boss=guardian
    T+=dt;update(dt)
    if(boss&&boss.hp<=0){bosses[f]=(i+1-(bossStart??i))*dt;bossStart=null}
  }
}
for(let i=0;i<count;i++)for(const build of ['3444','3222','4444'])for(const moving of [true,false])
  console.log(JSON.stringify(play(['ember','torch','frost','dawn','onyx'][i]||'mage'+i,build,moving)))
