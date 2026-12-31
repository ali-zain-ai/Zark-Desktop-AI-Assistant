import { useEffect, useState, useRef } from 'react';
import './SignalGlass.css';

export type Signal = { id:number; query:string; start:number; tool?:string; pending?:boolean; sites?:string[]; failed?:boolean; complete?:boolean };
let audio: AudioContext | undefined;
function arm(){
  try { audio ??= new AudioContext(); if(audio.state==='suspended')void audio.resume().catch(()=>{}); } catch {}
}
function ping(done:boolean, volume:number){
  const a=audio;
  if(!a || a.state!=='running'||!volume)return;
  const cue=(delay:number,from:number,to:number,duration:number,gain:number)=>{
    const at=a.currentTime+delay, osc=a.createOscillator(), level=a.createGain();
    osc.type='sine';osc.frequency.setValueAtTime(from,at);osc.frequency.exponentialRampToValueAtTime(to,at+duration);
    level.gain.setValueAtTime(0,at);level.gain.linearRampToValueAtTime(gain*Math.min(1,volume/100),at+.008);
    level.gain.exponentialRampToValueAtTime(.00001,at+duration);
    osc.connect(level).connect(a.destination);osc.start(at);osc.stop(at+duration+.01);
  };
  if(done){cue(0,990,810,.19,.032);cue(.055,1480,1440,.23,.016)}
  else {cue(0,360,98,.32,.046);cue(.028,545,1500,.13,.022);cue(.112,1730,1480,.07,.015)}
}
// A shuffle bag keeps consecutive requests distinct even across HUD reloads.
let previous=-1;
function nextView(){
  try{
    const key='ultron.glass.cycle';
    const saved=JSON.parse(localStorage.getItem(key)||'{"q":[0,1,2,3]}');
    let q:number[]=saved.q||[];
    if(!q.length){
      q=[0,1,2,3];
      for(let i=3;i>0;i--){const j=Math.floor(Math.random()*(i+1));[q[i],q[j]]=[q[j],q[i]]}
      if(q[0]===saved.last)[q[0],q[1]]=[q[1],q[0]];
    }
    const last=q.shift()!;
    localStorage.setItem(key,JSON.stringify({q,last}));
    return previous=last;
  }catch{return previous=(previous+1)%4}
}
const panels=[
  ['lt','rc','lb'],['rt','lc','rb'],['lb','rt','lt'],['rb','lt','rt']
];
const lines: Record<string,string>={
  lt:'M408 190 L352 134 H239',rt:'M592 190 L648 134 H761',
  lb:'M408 310 L350 368 H239',rb:'M592 310 L650 368 H761',
  lc:'M380 250 H218',rc:'M620 250 H782'
};
const icons=[
  'M3 12h3m2-6v12m4-16v20m4-14v8m2-4h3',
  'M2 6l7 6-7 6M11 18h11',
  'M12 2l10 6v9l-10 5-10-5V8zM2 8l10 5 10-5M12 13v9'
];
function Glyph({n}:{n:number}){
  return <svg width="19" height="19" viewBox="0 0 24 24"><path d={icons[n]} stroke="currentColor" fill="none" strokeWidth="1.7"/></svg>
}
export function SignalGlass({signal:s,active,answer,volume,identity='Zark'}:{identity?:string;signal:Signal|null;active:boolean;answer:string;volume:number}){
  const [shown,show]=useState(false),[end,exit]=useState(false);
  const [view,selectView]=useState(0), last=useRef<number|null>(null);
  const [elapsed,tick]=useState(0);
  const sound=useRef(volume);sound.current=volume;
  useEffect(()=>{
    if(!volume)return;
    window.addEventListener('pointerdown',arm,true);window.addEventListener('keydown',arm,true);
    return ()=>{window.removeEventListener('pointerdown',arm,true);window.removeEventListener('keydown',arm,true)}
  },[!!volume]);
  useEffect(()=>{
    if(!s||last.current===s.id)return;
    last.current=s.id;selectView(nextView());
    tick(0);show(true);exit(false);ping(false,sound.current);
  },[s?.id]);
  useEffect(()=>{
    if(!s||!shown||s.complete||!active)return;
    const timer=setInterval(()=>tick((performance.now()-s.start)/1000),200);
    return ()=>clearInterval(timer);
  },[s?.id,shown,active,s?.complete]);
  useEffect(()=>{
    if(!s?.complete)return;
    tick((performance.now()-s.start)/1000);
    if(!s.failed)ping(true,sound.current);
  },[s?.id,s?.complete]);
  useEffect(()=>{
    if(!s||active)return;
    const wait=s.complete?2400:150;
    const t=setTimeout(()=>exit(true),wait),u=setTimeout(()=>show(false),wait+290);
    return ()=>{clearTimeout(t);clearTimeout(u)};
  },[s?.id,active,s?.complete]);
  if(!shown||!s)return null;
  const names:Record<string,string>={web_search:'Web search',get_weather:'Weather',look:'Vision',open_app:'Launch app',open_website:'Open website',read_screen:'Screen reader'};
  const tool=s.tool && (names[s.tool]||s.tool.replace(/_/g,' '));
  const status=s.failed?'Interrupted':s.complete?'Reply ready':s.pending?tool:answer?'Receiving reply':s.tool?'Reading results':'Processing';
  const sites=s.sites||[];
  const pos=panels[view];
  return <div key={s.id} className={'sg-field sg-v'+view+(end?' sg-out':'')+(s.complete?' sg-finished':'')} aria-hidden="true">
    <div className="sg-target">
      <svg viewBox="0 0 200 200">
        <circle cx="100" cy="100" r="97" strokeDasharray={['1 6','22 12','45 54','2 3'][view]} />
        <circle cx="100" cy="100" r="91" strokeWidth="2" strokeDasharray={['32 110.94','6 137','20 51.5','62 81'][view]}/>
        <path d="M100 1v10M100 189v10M1 100h10M189 100h10" />
      </svg>
    </div>
    <svg className="sg-wires" viewBox="0 0 1000 500" preserveAspectRatio="none">
      {pos.map((k,i)=><g key={k}>
        <path d={lines[k]} pathLength="100" className="sg-link"/>
        <path d={lines[k]} pathLength="100" className="sg-charge" style={{animationDelay:i*.29+'s'}}/>
        <circle cx={Number(lines[k].slice(1,4))} cy={Number(lines[k].slice(5,8))} r="4"/>
      </g>)}
    </svg>
    <section className={'sg-pane sg-in sg-'+pos[0]}>
      <header><Glyph n={0}/>ECHO <span>INPUT</span></header>
      <strong dir="auto">{s.query}</strong>
      <div className="sg-wave">{Array.from({length:36},(_,i)=><i key={i} style={{height:18+Math.abs(Math.sin(i*.81+view)*Math.cos(i*.28))*82+'%', animationDelay:-i*.073+'s'}}/>)}</div>
    </section>
    <section className={'sg-pane sg-reply sg-'+pos[1]}>
      <header><Glyph n={1}/>CORTEX <span>{elapsed.toFixed(1)} S</span></header>
      <b key={status}>{status}</b>
      {answer&&!s.pending?<p dir="auto">{answer}</p>:<div className="sg-scan"><em/></div>}
    </section>
    <section className={'sg-pane sg-sources sg-'+pos[2]}>
      <header><Glyph n={2}/>SCOUT<span>{sites.length?'SOURCES':'CHANNEL'}</span></header>
      <div className="sg-details"><div className="sg-radar"><i/></div><div>
        {sites.length?sites.slice(0,3).map((site,i)=><small key={site} style={{animationDelay:i*.105+'s'}}>{site}</small>):<small>{tool||identity} {s.pending?'· active':''}</small>}
      </div></div>
    </section>
  </div>
}
