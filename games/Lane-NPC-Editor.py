# -*- coding: utf-8 -*-
"""Lane Splitter | Sidewalk dialogue editor for Windows. Python 3.9+ with Tk.
Open this program, or drop lane-splitter.html onto its launcher. Saves are local.
"""
import base64
import ctypes
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

VERSION = 1
START = b'<script type="application/json" id="lane-neighborhood-data">'
END = b'</script>'
PLUGIN = b'const neighborhood=(()=>{'
JS = r"""// Neighborhood dialogue. Child pedestrians use their own small, noncombat render pool.
const neighborhood=(()=>{
 const cfg=JSON.parse(document.getElementById('lane-neighborhood-data').textContent);
 const pool=[],history=new Map(),names=['Kai','Ari','Mia','Zoe','Leo','Sam','Max','Remy'];
 const storeName='neighborhood.lollipops.1';
 let count=clamp(Math.floor(+store.get(storeName,0)||0),0,999),tracking=!!store.get('neighborhood.pin',false),line=null,clockTime=0,nearby=null,voice=null,cooldown=0,marked=null,closeKey='';
 let nextScan=-1,points=[],farewell=null,batches=null;
 const bubble=document.createElement('div'),mark=document.createElement('div');
 bubble.className='lnSpeech';bubble.setAttribute('role','status');bubble.hidden=true;
 bubble.innerHTML='<b></b><span></span>';
 mark.className='lnPin';mark.hidden=true;
 document.body.append(bubble,mark);
 function quiet(){
  if(voice){voice.pause();voice.removeAttribute('src');voice=null}
 }
 function reset(){
  quiet();line=null;nearby=marked=null;points=[];history.clear();closeKey='';mark.hidden=bubble.hidden=true;
  for(let a of pool){a.o.visible=false;a.key=null}
  nextScan=-1;farewell=null;clockTime=cooldown=0;draw()
 }
 cleanup(()=>{reset();mark.remove();bubble.remove();if(batches)for(let m of batches){scene.remove(m);m.geometry.dispose();m.material.dispose();m.dispose?.()}});
 // All active pedestrians share four draw calls, including shadows and candy.
 function makeBatches(){
  const t=THREE;
  function make(shape,capacity,material=new t.MeshLambertMaterial({color:0xffffff})){
   let m=new t.InstancedMesh(shape,material,capacity*7);
   m.frustumCulled=false;m.instanceMatrix.setUsage(t.DynamicDrawUsage);
   m.setColorAt(0,new t.Color(0xffffff));m.count=0;scene.add(m);return m
  }
  batches=[make(new t.BoxGeometry(1,1,1),28),make(new t.SphereGeometry(.5,12,9),20),
   make(new t.TorusGeometry(.046,.009,5,17),2,new t.MeshBasicMaterial()),
   make(new t.CircleGeometry(1,15),1,new t.MeshBasicMaterial({transparent:true,opacity:.21,depthWrite:false}))]
 }
 function submit(o){
  const m=o.lnMesh;if(!m)return;
  m.setMatrixAt(m.count,o.matrixWorld);m.setColorAt(m.count++,o.lnColor)
 }
 function draw(){
  if(!batches)return;
  for(let m of batches)m.count=0;
  for(let a of pool)if(a.o.visible&&a.key){a.o.updateMatrixWorld(true);a.o.traverseVisible(submit)}
  for(let m of batches){m.visible=m.count>0;if(m.visible)m.instanceMatrix.needsUpdate=m.instanceColor.needsUpdate=true}
 }
 function model(i){
  if(!batches)makeBatches();
  const t=THREE,root=group(),body=group(),cap=group();root.add(body);body.add(cap);
  const paint=new Map(),skin=[0xb87047,0x824b34,0xeeb487,0xd49567,0x77402a,0xf4ba86][i%6];
  const top=[0x12b6b4,0xf05b39,0x7650d4,0xffb42a,0x2f70de,0xe44794][i%6],sole=0xeff4ff,jean=0x24395f,dark=0x171c29;
  function part(parent,color,x,y,z,w,h,d,soft=false){
   if(!paint.has(color))paint.set(color,new t.Color(color).convertSRGBToLinear());
   let o=new t.Object3D();o.lnMesh=batches[+soft];o.lnColor=paint.get(color);
   o.position.set(x,y,z);o.scale.set(w,h,d);parent.add(o);return o
  }
  const g=(p,x,y,z)=>{let o=group();p.add(o);o.position.set(x,y,z);return o};
  part(root,0x10121e,0,.014,0,.334,.221,1,3).rotation.x=-Math.PI/2;
  part(body,top,0,.702,0,.347,.397,.242);
  part(body,top,0,.857,.091,.387,.138,.239,true);
  part(body,0x1d3044,0,.733,.164,.31,.342,.16);
  part(body,0xe9a437,0,.681,.249,.237,.13,.044);
  part(body,sole,0,.737,-.128,.098,.087,.015).rotation.z=.76;
  part(body,skin,0,.93,0,.132,.146,.137);
  cap.position.y=1.091;
  part(cap,skin,0,0,-.018,.36,.37,.342,true);
  part(cap,0x352426,0,.079,.035,.39,.303,.323,true);
  part(cap,top,0,.137,0,.411,.205,.398,true);
  part(cap,top,0,.109,-.137,.37,.038,.25,true);
  part(cap,0xfff7c9,0,.165,-.166,.073,.06,.031);
  part(cap,0x783627,0,-.074,-.177,.048,.012,.012);
  for(let d of [-1,1])part(cap,0x783627,d*.029,-.068,-.175,.021,.012,.012).rotation.z=d*.69;
  const limbs=[];
  for(let d of [-1,1]){
   part(cap,dark,.066*d,-.005,-.178,.027,.041,.018,true);
   part(cap,skin,.171*d,-.015,0,.059,.075,.078,true);
   part(body,0x233859,.114*d,.761,-.122,.046,.261,.028);
   let leg=g(body,.093*d,.529,0),arm=g(body,.218*d,.863,0);
   part(leg,jean,0,-.211,0,.139,.422,.15);
   part(leg,sole,0,-.466,-.037,.153,.117,.246);
   part(leg,top,0,-.447,-.069,.154,.057,.19);
   part(arm,top,0,-.152,0,.115,.303,.158);
   part(arm,skin,0,-.332,0,.118,.132,.142,true);
   limbs.push({arm,leg,d})
  }
  let candy=g(limbs[1].arm,0,-.365,-.04);
  part(candy,sole,0,-.076,0,.018,.171,.018);
  part(candy,0xf63377,0,-.208,0,.157,.157,.074,true);
  for(let d of [-1,1]){
   part(candy,0xffedc7,0,-.208,.03*d,1,1,1,2)
  }
  candy.visible=false;
  return {o:root,body,cap,limbs,candy,key:null}
 }
 function caption(a,event){
  let choices=cfg.lines.filter(r=>r.event===event&&r.enabled&&(r.text||r.audio&&r.play!==false));
  if(!choices.length)return;
  let key=event+':'+a.key,n=(history.get(key)||0)%choices.length,r=choices[n];
  if(history.size>128)history.clear();history.set(key,n+1);
  quiet();farewell=null;line={key:a.key,event,until:clockTime+Math.max(1,Math.min(25,r.seconds)),name:a.name};
  bubble.querySelector('b').textContent=a.name;
  bubble.querySelector('span').textContent=r.text||'♪';
  if(r.play!==false&&r.audio&&cfg.volume>0&&+S.volume>0&&!S.muted){
   try{let clip=voice=new Audio(r.audio);clip.volume=clamp(+S.volume*cfg.volume,0,1);
    const activeLine=line;
    clip.onloadedmetadata=()=>{if(line===activeLine&&Number.isFinite(clip.duration))line.until=Math.max(line.until,clockTime+clip.duration)};
    clip.play().catch(()=>{if(clip===voice)voice=null})
   }catch{}
  }
  a.wave=clockTime+1.45
 }
 function scan(){
  const found=[],who=meTarget(),pct=cfg.density/100;
  if(CITY)for(let [k,citizens] of cityWalkers){
   const p=citizens[0];if(!p||!Number.isFinite(p.c+p.d+p.a)||p.d-p.c<9)continue;
   let seed=p.id+937*p.side;
   for(let n=0;n<2;n++){
    let h=hash(seed+n*99.71+37.3);
    if(h>pct||!pct)continue;
    const z0=p.c+(p.d-p.c)*(.249+n*.5)+(hash(seed+n*3.21)-.5)*15;
    let x=p.side*(p.a+.22),z=z0+Math.sin(clock()*.169+seed+n)*5.34;
    if(Math.abs(x-who.x)>118||Math.abs(z-who.s)>118)continue;
    if(urbanPark(x,z)&&bayBed(x,z)>.22||openWater(x,z)||gone(x,z)||bldAt(x,1.06,-z,.235))continue;
    found.push({key:'c'+k+'_'+n,x,s:z,y:STREET_FLOOR,phase:seed+n,seed:Math.abs(p.id+n*9)})
   }
  }
  if(EARTH&&earthTown&&!earthTown.waiting)for(let a of earthTown.crowd){
   let p=a.p;if(!p||p.dead||!Number.isFinite(a.x+a.z+p.id)||hash(p.id*3.71+4.1)>pct*.36||!pct)continue;
   let x=a.x-1.55*Math.sin(p.h||0),s=-a.z-1.55*Math.cos(p.h||0);
   if(!earthTown.foxClear(x,s,.27,1.42))continue;
   found.push({key:'e'+(p.netKey||p.id),x,s,y:.045,anchor:a,seed:Math.abs(p.id|0)})
  }
  found.forEach(a=>a.dist=Math.hypot(a.x-who.x,a.s-who.s));
  points=found.sort((a,b)=>a.dist-b.dist).slice(0,isTouch?4:7);
  for(let a of pool)if(!points.some(p=>p.key===a.key)){a.key=null;a.o.visible=false}
  for(let p of points){
   let a=pool.find(a=>a.key===p.key);
   if(!a){
    a=pool.find(a=>!a.key);if(!a){a=model(pool.length);pool.push(a)}
    Object.assign(a,{key:p.key,x:p.x,s:p.s,wave:-1,gift:-1,y:p.y,name:names[p.seed%names.length],heading:0,stride:0});a.candy.visible=false
   }
   a.route=p
  }
 }
 function visible(a,m){
  let dx=a.x-m.x,dz=m.s-a.s,dy=a.y+1-m.y,dir=v3(dx,dy,dz),d=dir.length();
  return Math.abs(dy)<1.85&&(d<.5||!bldRay(v3(m.x,m.y,-m.s),dir.normalize(),d-.16))
 }
 function eligible(){
  return playingFoot()&&!WALK.swim&&!WALK.steed&&!WALK.tumble&&!WALK.aiming&&!sub&&!job&&!lifted&&!PM.open&&!freeRail?.aboard()&&sheet.hidden&&!studio.active
 }
 function interact(a,give){
  if(!a?.key||!eligible()||clockTime<cooldown||nearby!==a)return;
  let m=meTarget();if(Math.hypot(m.x-a.x,m.s-a.s)>3.45||!visible(a,m))return;
  if(give){
   if(!count)return;
   count--;store.set(storeName,count);a.gift=clockTime+10;
   if(!cfg.lines.some(r=>r.enabled&&r.event==='give'))msg('Lollipop given',count+' left')
  }
  cooldown=clockTime+1.16;a.wave=clockTime+1.5;
  caption(a,give?'give':'talk')
 }
 function project(a,b,height){
  let v=v3(a.x,a.y+height,-a.s).project(camera);
  if(!Number.isFinite(v.x+v.y+v.z)||Math.abs(v.z)>1||Math.abs(v.x)>1.05||v.y< -1.2){b.hidden=true;return}
  b.hidden=false;
  b.style.left=clamp((1+v.x)*innerWidth*.5,Math.min(134,innerWidth*.48),innerWidth-Math.min(134,innerWidth*.48))+'px';
  b.style.top=clamp((1-v.y)*innerHeight*.5,b===bubble?106:64,innerHeight*.8)+'px'
 }
 function frame(dt,ui){
  if(!GIANT_MAP)return;
  mark.hidden=bubble.hidden=true;
  if(state!=='play'||SPACE.on||earthTown?.waiting){
   for(let a of pool)a.o.visible=false;
   if(voice)quiet();closeKey='';nearby=marked=line=farewell=null;draw();return
  }
  if(paused)dt=0;
  clockTime+=dt;
  if(nextScan<clockTime){scan();nextScan=clockTime+.41}
  const me=meTarget(),can=ui&&eligible(),t=clock();let candidate=null,best=3.25,prev=nearby;nearby=marked=null;
  if(line&&clockTime>=line.until){line=null;quiet()}
  if(voice)voice.volume=S.muted?0:clamp(+S.volume*cfg.volume,0,1);
  for(let a of pool){
   if(!a.key)continue;
   let p=a.route,x=p.x,z=p.s;
   if(CITY)z+=(Math.sin(t*.169+p.phase)-Math.sin(p.at??(p.at=t*.169+p.phase)))*5.34;
   else if(p.anchor){x=p.anchor.x-1.55*Math.sin(p.anchor.p.h||0);z=-p.anchor.z-1.55*Math.cos(p.anchor.p.h||0)}
   let dist=Math.hypot(me.x-a.x,me.s-a.s);
   let talk=can&&dist<3.9&&visible(a,me),moving=false;
   if(!talk&&dt>0){
    let dx=x-a.x,ds=z-a.s,gap=Math.hypot(dx,ds);
    if(gap>.027){
     let step=Math.min(gap,dt*(p.anchor?1.76:1.17));a.x+=dx/gap*step;a.s+=ds/gap*step;
     a.stride+=step*5.33;moving=true;a.heading+=wrapPI(Math.atan2(dx,ds)-a.heading)*Math.min(1,dt*7)
    }
   }else if(talk)a.heading+=wrapPI(Math.atan2(me.x-a.x,me.s-a.s)-a.heading)*Math.min(1,dt*9);
   if(talk&&dist<best){candidate=a;best=dist}
   a.dist=dist;if(!marked||dist<marked.dist)marked=a;
   a.o.visible=dist<72;
   if(!a.o.visible)continue;
   a.o.position.set(a.x,a.y,-a.s);a.o.rotation.y=-a.heading;
   let lift=moving?Math.sin(a.stride):0;
   a.body.position.y=moving?.034*Math.abs(lift):.008*Math.sin(t*2.5+p.seed);
   a.cap.rotation.y=talk?.044*Math.sin(t*4):.17*Math.sin(t*1.8+p.seed);a.cap.rotation.x=talk?-.15:.022;
   a.candy.visible=a.gift>clockTime;
   for(let {leg,arm,d}of a.limbs){
    leg.rotation.x=.414*lift*d;arm.rotation.x=-.34*lift*d;
    arm.rotation.z=.075*d;
    if(a.candy.visible&&d===1){arm.rotation.x=2.18;arm.rotation.z=.18}
    if(d===-1&&a.wave>clockTime){arm.rotation.z=-2.39+.253*Math.sin(t*12);arm.rotation.x=.26}
   }
  }
  draw();nearby=candidate;
  if(can&&closeKey!==(candidate?.key||'')){
   if(candidate){farewell=null;caption(candidate,'approach')}
   else if(prev?.key){
    if(line&&line.key===prev.key&&line.event!=='approach'&&line.until-clockTime>.36)farewell=prev.key;
    else caption(prev,'leave')
   }
   closeKey=candidate?.key||''
  }else if(!WALK)closeKey='';
  if(can&&!line&&farewell){
   const a=pool.find(a=>a.key===farewell);farewell=null;if(a&&a.dist<12)caption(a,'leave')
  }
  if(ui&&candidate){
   let a=candidate;
   prompt(a.name+'   /   Neighborhood',count?count+' lollipop'+(count===1?'':'s')+' in bag':'Lollipops in the mod menu','Talk  E',()=>interact(a,false),count?'Give  V':'',count?()=>interact(a,true):null)
  }
  const speaker=line&&pool.find(a=>a.key===line.key);
  if(ui&&speaker?.o.visible&&speaker.dist<12&&visible(speaker,me))project(speaker,bubble,1.57);
  const show=tracking?marked:nearby;
  if(ui&&show&&show!==speaker&&show.dist<75&&show.dist>3&&visible(show,me)){mark.textContent=show.name+'   '+Math.ceil(show.dist)+' m';project(show,mark,1.56)}
 }
 function mod(el){
  if(!GIANT_MAP)return;
  let d=document.createElement('section');d.className='lnGift';
  d.innerHTML='<div><strong>Lollipops</strong><small></small></div><button type="button">+1</button><button type="button">+5</button>';
  const refresh=()=>d.querySelector('small').textContent=count+' in inventory   ·   Give on foot';
  [...d.querySelectorAll('button')].forEach((b,i)=>b.onclick=()=>{
   let old=count;count=Math.min(999,count+(i?5:1));store.set(storeName,count);tracking=true;store.set('neighborhood.pin',true);
   refresh();msg(count>old?'Added '+(count-old)+' to inventory':'Inventory full','Find a pink dot on the map')
  });
  refresh();el.prepend(d)
 }
 function inventory(){
  if(!GIANT_MAP)return;
  card('Lollipops  × '+count,(tracking?'Pink map marker on':'Show the nearest kid')+'   ·   '+(count?'V to give on foot':'Add with / in Mods'),'box',()=>{
   tracking=!tracking;store.set('neighborhood.pin',tracking);guide(1)
  },tracking,false);
  const item=$('cityGrid').lastElementChild;item.classList.add('lnBag');
  item.querySelector('path').setAttribute('d','M11 13l-8 8M21 8a6 6 0 1 1-12 0 6 6 0 1 1 12 0ZM14 9c-2-2 2-4 3-1 1 4-6 5-6 0')
 }
 function radar(c,P,W,pin){
  if(!tracking||!marked||!marked.key)return;
  let [x,y]=pin(...P(marked.x,marked.s),12);
  c.save();c.beginPath();c.arc(x,y,Math.max(5,W*.022),0,2*Math.PI);c.fillStyle='#ff5692';c.fill();c.strokeStyle='white';c.lineWidth=1.7;c.stroke();c.restore()
 }
 return {frame,reset,mod,inventory,radar}
})();""".encode('utf-8')
CSS = r""".lnSpeech,.lnPin{position:fixed;z-index:24;pointer-events:none;transform:translate(-50%,-100%);border-radius:14px;box-sizing:border-box;box-shadow:0 6px 19px #0005;text-align:center;line-height:1.25;font:700 15px/1.28 "Segoe UI",sans-serif;letter-spacing:0}
.lnSpeech[hidden],.lnPin[hidden]{display:none!important}
.lnSpeech{max-width:min(265px,84vw);padding:9px 15px 11px;color:#151d32;background:#fffdf7;min-width:86px;overflow-wrap:anywhere}
.lnSpeech:after,.lnPin:after{content:"";position:absolute;top:99%;left:calc(50% - 7px);border:7px solid transparent;border-top:9px solid #fffdf7}
.lnSpeech b{display:block;font-size:11px;color:#ae2056;letter-spacing:1.25px;margin:0 0 2px;text-transform:uppercase}
.lnSpeech span{white-space:pre-line;display:block}
.lnPin{background:#ff86b6;color:#231a2d;padding:5px 11px;font-size:12px;white-space:pre}
.lnPin:after{border-top-color:#ff86b6}
#modBody .lnGift{display:flex;gap:7px;align-items:center;border:1px solid #eb81aa66;border-radius:12px;background:linear-gradient(110deg,#392437,#192439);padding:11px;margin:0 0 12px}
.lnGift>div{flex:1;min-width:0}.lnGift strong{color:#ffb6d2;display:block;font-size:16px}.lnGift small{display:block;color:#dddbe6;font-size:12px;margin-top:3px}
#modBody .lnGift button{flex:0 0 48px;height:41px;margin:0;border:0;border-radius:9px;background:#ffb4cf;color:#281327;font:800 16px "Segoe UI",sans-serif;cursor:pointer}#modBody .lnGift button:hover{background:#ffe0eb}
#cityGrid .lnBag svg,#cityGrid .lnBag b{color:#ffacc9}#cityGrid .lnBag.active{border-color:#fd92ba;background:linear-gradient(105deg,#412337,#1e2939)}
@media(max-height:500px){.lnSpeech{padding:4px 10px 6px;font-size:13px;max-width:min(320px,78vw)}.lnSpeech b{font-size:10px}}""".encode('utf-8')
EVENTS = {'give':'Give a lollipop', 'talk':'Talk', 'approach':'Walk up', 'leave':'Walk away'}
HINTS = {'give':'Press V nearby on foot. Each gift uses one lollipop.',
         'talk':'Press E near a kid on foot. No item needed.',
         'approach':'Triggers once when you walk within 3.25 m.',
         'leave':'Triggers when you leave talking range and stay in earshot.'}
MIME = {'.wav':'audio/wav', '.mp3':'audio/mpeg', '.m4a':'audio/mp4', '.ogg':'audio/ogg'}
PER_CLIP, MAX_TOTAL = 5*1024**2, 24*1024**2

def row(event='talk', text='', seconds=4):
    return dict(event=event, text=text, seconds=seconds, enabled=True, play=True, audio='', file='')

def defaults():
    return dict(version=VERSION, density=76, volume=1, lines=[
        row('give','Whoa, a lollipop! Thanks!'), row('talk','That bike is so cool!'),
        row('approach','Hey there!', 2.5), row('leave','See you around!', 2.5)])

def check_sound(data, ext):
    if ext not in MIME or len(data)<16 or len(data)>PER_CLIP:
        raise ValueError('Choose a WAV, MP3, M4A or OGG file under 5 MB.')
    ok = {'.wav': data[:4]==b'RIFF' and data[8:12]==b'WAVE',
          '.mp3': data[:3]==b'ID3' or data[0]==255 and data[1]&224==224,
          '.m4a': data[4:8]==b'ftyp', '.ogg': data[:4]==b'OggS'}
    if not ok[ext]:
        raise ValueError('The clip does not match its file extension. Try a WAV or MP3.')

def load_sound(path):
    path=Path(path)
    if path.stat().st_size>PER_CLIP:
        raise ValueError('The clip is larger than 5 MB. Use a shorter clip.')
    data=path.read_bytes()
    ext=path.suffix.lower()
    check_sound(data, ext)
    return {'audio':'data:'+MIME[ext]+';base64,'+base64.b64encode(data).decode('ascii'), 'file':path.name}

def unpack_sound(line):
    ext=Path(line['file']).suffix.lower()
    prefix, sep, content=line['audio'].partition(',')
    if ext not in MIME or prefix!='data:'+MIME[ext]+';base64' or not sep or len(content)>PER_CLIP*1.34:
        raise ValueError('Unrecognized embedded clip.')
    data=base64.b64decode(content,validate=True)
    check_sound(data,ext)
    return data,ext

def number(n,lo,hi):
    return type(n) in (float,int) and lo<=n<=hi

def validate(cfg):
    if not isinstance(cfg,dict) or cfg.get('version')!=VERSION:
        raise ValueError('This dialogue file needs a different version of the editor.')
    if not number(cfg.get('density'),0,100) or not number(cfg.get('volume'),0,1):
        raise ValueError('Invalid spawn chance or volume.')
    lines=cfg.get('lines')
    if not isinstance(lines,list) or not 1<=len(lines)<=64:
        raise ValueError('Use 1 to 64 dialogue lines.')
    n=0
    for i,r in enumerate(lines,1):
        if (not isinstance(r,dict) or not isinstance(r.get('event'),str) or r['event'] not in EVENTS
            or type(r.get('enabled')) is not bool or type(r.get('play')) is not bool or not number(r.get('seconds'),1,25)
            or not all(isinstance(r.get(k),str) for k in ('text','audio','file'))):
            raise ValueError('Check the trigger and time on line %s. Use 1 to 25 seconds.'%i)
        if len(r['text'])>160 or len(r['file'])>260 or r['text'].count('\n')>4:
            raise ValueError('Line %s is too long. Use up to 160 characters and 5 lines.'%i)
        if r['enabled'] and not r['text'].strip() and not (r['audio'] and r['play']):
            raise ValueError('Type a message or turn on a clip on line %s, or disable that line.'%i)
        if r['audio']:
            n+=len(unpack_sound(r)[0])
            if n>MAX_TOTAL:
                raise ValueError('Use up to 24 MB of audio in total.')
    return cfg

# Only the JSON changes after the first installation. Never run code from an opened HTML file.
HOOKS = [
    (b'function mods(el){', JS+b'\nfunction mods(el){\n neighborhood.mod(el);'),
    (b'stock.forEach(([name,k,w,l,h],j)=>card(name,', b'neighborhood.inventory();\n  stock.forEach(([name,k,w,l,h],j)=>card(name,'),
    (b'apeFrame(dt,ui);apeCamera(dt);', b'apeFrame(dt,ui);apeCamera(dt);\n neighborhood.frame(dt,ui);'),
    (b'function reset(localLife=false){', b'function reset(localLife=false){\n neighborhood.reset();'),
    (b'function radar(g,P,W,pin){', b'function radar(g,P,W,pin){\n if(GIANT_MAP)neighborhood.radar(g,P,W,pin);')]
def locate(data):
    if b'function metropolis(){' not in data or b'function streetBlock(side,row,col){' not in data:
        raise ValueError('Choose the Lane Splitter game HTML. For the website, open games/lane-splitter.html inside the extracted folder.')
    if START not in data:
        if PLUGIN in data or b'lane-neighborhood-data' in data or data.count(b'</head>')!=1 or any(data.count(a)!=1 for a,_ in HOOKS):
            raise ValueError('The game build is incompatible or incomplete. No changes were made. Use the included Lane Splitter file.')
        return None
    a=data.index(START)+len(START)
    b=data.find(END,a)
    if (b<0 or b-a>36*1024**2 or data.count(START)!=1 or data.count(PLUGIN)!=1
        or any(b'neighborhood.'+key+b'(' not in data for key in (b'mod',b'inventory',b'reset',b'radar',b'frame'))):
        raise ValueError('The dialogue section is incomplete. Restore a backup of the game.')
    return a,b

def read_config(data):
    pos=locate(data)
    if not pos:
        return defaults()
    return validate(json.loads(data[pos[0]:pos[1]]))

def install(data, cfg):
    validate(cfg)
    pos=locate(data)
    safe=json.dumps(cfg,ensure_ascii=True,separators=(',',':'),allow_nan=False)
    safe=safe.replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026').encode('ascii')
    if pos:
        # Reject malformed configuration rather than overwriting unknown data.
        validate(json.loads(data[pos[0]:pos[1]]))
        return b''.join((data[:pos[0]],safe,data[pos[1]:]))
    # Patch exact, unique byte ranges. Keep unrelated game data and line endings intact.
    edits=[(data.index(k),len(k),v) for k,v in HOOKS]
    edits.append((data.index(b'</head>'),0,b'<style id="ln-style">\n'+CSS+b'\n</style>\n'+START+safe+END+b'\n'))
    out=[]
    prev=0
    for offset,n,value in sorted(edits):
        out.extend((data[prev:offset], value))
        prev=offset+n
    out.append(data[prev:])
    return b''.join(out)

def read_game(path):
    p=Path(path)
    if p.suffix.lower() not in ('.htm','.html') or not p.is_file() or p.is_symlink():
        raise ValueError('Choose an existing Lane Splitter HTML file.')
    if p.stat().st_size>160*1024**2:
        raise ValueError('This file is too large to safely edit.')
    return p.read_bytes()

def digest(data):
    return hashlib.sha256(data).digest()

def save_game(path, cfg, expected):
    path=Path(path)
    old=read_game(path)
    if digest(old)!=expected:
        raise ValueError('The file changed after you opened it. Reopen the current version before editing.')
    new=install(old,cfg)
    if read_config(new)!=cfg:
        raise ValueError('Verification failed before saving.')
    if new==old:
        return expected,None
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    bak=path.with_name(path.name+'.'+stamp+'.bak')
    tmp=None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.lane-',suffix='.tmp',delete=False) as f:
            tmp=Path(f.name)
            f.write(new)
            f.flush()
            os.fsync(f.fileno())
        shutil.copymode(path,tmp)
        if digest(tmp.read_bytes())!=digest(new):
            raise OSError('The new file could not be verified. Check your free disk space.')
        with bak.open('xb') as f:
            f.write(old)
            f.flush()
            os.fsync(f.fileno())
        if digest(bak.read_bytes())!=expected or digest(read_game(path))!=expected:
            raise ValueError('Backup failed or the game changed during saving. The original has not been replaced.')
        os.replace(tmp,path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
    return digest(new),bak

BG='#0f1521'
PANEL='#192335'
FIELD='#101929'
ACCENT='#dcfa55'
PINK='#ff9abe'
LIGHT='#f2f6fe'
MUTED='#abbad0'
BUTTON='#2c3b52'
BORDER='#36445b'

def mci(command, quiet=False):
    if sys.platform!='win32':
        if quiet:return ''
        raise OSError('Recording and preview require Windows. You can still choose a clip.')
    buf=ctypes.create_unicode_buffer(512)
    api=ctypes.windll.winmm
    err=api.mciSendStringW(command,buf,len(buf),None)
    if err and not quiet:
        api.mciGetErrorStringW(err,buf,len(buf))
        raise OSError(buf.value or 'Windows audio is unavailable.')
    return buf.value

class Editor:
    def __init__(self,root,initial=None):
        self.root=root
        self.path=None
        self.fingerprint=None
        self.cfg=defaults()
        self.index=0
        self.dirty=False
        self.updating=True
        self.recording=False
        self.playing=False
        self.work=None
        self.timer=None
        self.play_timer=None
        self.root.title('Lane Splitter   /   NPC Editor')
        self.root.configure(bg=BG)
        w,h=min(root.winfo_screenwidth()-30,970),min(root.winfo_screenheight()-95,690)
        root.geometry('%dx%d+%d+%d'%(w,h,max(0,(root.winfo_screenwidth()-w)//2),max(0,(root.winfo_screenheight()-h-55)//2)))
        root.minsize(min(810,w),min(615,h))
        root.protocol('WM_DELETE_WINDOW',self.close)
        root.bind('<Control-s>', lambda e:self.save())
        root.bind('<Control-o>', lambda e:self.choose())
        self.event=tk.StringVar()
        self.seconds=tk.StringVar()
        self.on=tk.BooleanVar(value=True)
        self.voice_on=tk.BooleanVar(value=True)
        self.density=tk.IntVar(value=76)
        self.volume=tk.IntVar(value=100)
        self.setup()
        self.display(0)
        for var in (self.event,self.seconds,self.on,self.voice_on,self.density,self.volume):
            var.trace_add('write',self.mark)
        self.text.bind('<<Modified>>',self.typed)
        self.updating=False
        if initial:self.open_path(initial)

    @staticmethod
    def frame(p,col=PANEL,**kw):
        return tk.Frame(p,bg=col,bd=0,**kw)
    @staticmethod
    def label(p,s='',size=13,col=LIGHT,bold=False,**kw):
        return tk.Label(p,text=s,fg=col,bg=p.cget('bg'),font=('Segoe UI',-size,'bold' if bold else 'normal'),anchor='w',padx=0,pady=0,**kw)
    @staticmethod
    def button(p,s,fn,kind=BUTTON,**kw):
        fg=BG if kind in (PINK,ACCENT) else LIGHT
        w=tk.Button(p,text=s,command=fn,font=('Segoe UI',-13,'bold'),bd=0,relief='flat',cursor='hand2',
                    fg=fg,bg=kind,disabledforeground='#73849e',activebackground='#f2ffad' if fg==BG else '#3d536e',
                    activeforeground=fg,padx=13,pady=8,highlightthickness=0,**kw)
        return w
    def setup(self):
        root=self.root
        style=ttk.Style(root)
        style.theme_use('clam')
        style.configure('TCombobox',foreground=LIGHT,fieldbackground=FIELD,background=BUTTON,
                        arrowcolor=LIGHT,selectbackground=FIELD,selectforeground=LIGHT,padding=6,bordercolor=BORDER)
        style.map('TCombobox',fieldbackground=[('readonly',FIELD)],foreground=[('readonly',LIGHT)])
        root.option_add('*TCombobox*Listbox.font',('Segoe UI',-14))
        root.option_add('*TCombobox*Listbox.background',FIELD)
        root.option_add('*TCombobox*Listbox.foreground',LIGHT)
        head=self.frame(root,BG)
        head.pack(fill='x',padx=21,pady=(13,10))
        logo=tk.Canvas(head,bg=BG,width=43,height=42,highlightthickness=0)
        logo.pack(side='left',padx=(0,10))
        for x,c in [(1,ACCENT),(12,'#98b544'),(23,'#42572b')]:
            logo.create_polygon(x,37,x+12,4,x+20,4,x+8,37,fill=c)
        words=self.frame(head,BG)
        words.pack(side='left')
        self.label(words,'L A N E    S P L I T T E R',11,ACCENT,True).pack(anchor='w')
        self.label(words,'NPC Dialogue',23,LIGHT,True).pack(anchor='w')
        self.button(head,'Open game…',self.choose).pack(side='right',padx=(10,0))
        self.source=self.label(head,'Choose lane-splitter.html',13,MUTED)
        self.source.pack(side='right')
        foot=self.frame(root,BG)
        foot.pack(side='bottom',fill='x',padx=21,pady=(9,14))
        self.save_btn=self.button(foot,'Save to game   Ctrl+S',self.save,ACCENT)
        self.save_btn.pack(side='right')
        self.status=self.label(foot,'Choose the game to begin. A backup is made before each change.',13,MUTED,wraplength=540,justify='left')
        self.status.pack(side='left',fill='x',expand=True,padx=(0,9))
        self.bar=self.frame(root)
        self.bar.pack(side='bottom',fill='x',padx=20,pady=(10,0))
        for col,setting,title in [(0,self.density,'Spawn chance'),(1,self.volume,'Voice volume')]:
            f=self.frame(self.bar)
            f.grid(row=0,column=col,padx=15,pady=7,sticky='ew')
            self.bar.columnconfigure(col,weight=1,uniform='pair')
            self.label(f,title,13,LIGHT,True).pack(side='left')
            v=self.label(f,'100%',13,ACCENT,True,width=5)
            v.pack(side='right')
            if col:self.vol_label=v
            else:self.spawn_label=v
            tk.Scale(f,orient='horizontal',variable=setting,from_=0,to=100,sliderlength=16,showvalue=0,
                bg=ACCENT,activebackground='#f5ffc6',troughcolor=FIELD,width=10,bd=0,highlightthickness=0,
                highlightbackground=PANEL,relief='flat').pack(side='left',fill='x',expand=True,padx=10)
        body=self.frame(root,BG)
        body.pack(fill='both',expand=True,padx=20)
        body.columnconfigure(0,weight=1,uniform='slot')
        body.columnconfigure(1,weight=2,uniform='slot')
        body.rowconfigure(0,weight=1)
        left=self.frame(body)
        left.grid(row=0,column=0,sticky='nsew',padx=(0,10))
        h=self.frame(left);h.pack(fill='x',padx=15,pady=(14,10))
        self.label(h,'Lines',17,LIGHT,True).pack(side='left')
        self.total=self.label(h,'',13,MUTED,True);self.total.pack(side='right')
        self.label(left,'Lines with the same trigger play in order, then repeat.',12,MUTED,wraplength=208,justify='left').pack(side='bottom',fill='x',padx=15,pady=(0,14))
        tools=self.frame(left);tools.pack(side='bottom',fill='x',padx=12,pady=10)
        for i,(s,fn) in enumerate([('+ Add',self.add),('Copy',lambda:self.add(True)),('Delete',self.remove)]):
            tools.columnconfigure(i,weight=1,uniform='actions')
            w=self.button(tools,s,fn)
            w.config(padx=2)
            w.grid(row=0,column=i,sticky='ew',padx=2)
        l=self.frame(left,FIELD);l.pack(fill='both',expand=True,padx=12)
        scroll=ttk.Scrollbar(l,orient='vertical')
        self.list=tk.Listbox(l,exportselection=False,selectmode='browse',height=3,width=1,activestyle='none',bg=FIELD,
                        selectbackground='#394658',selectforeground=ACCENT,bd=0,highlightthickness=0,fg=LIGHT,
                        font=('Segoe UI',-15),yscrollcommand=scroll.set)
        scroll.config(command=self.list.yview);scroll.pack(side='right',fill='y')
        self.list.pack(fill='both',expand=True)
        self.list.bind('<<ListboxSelect>>',self.select)
        right=self.frame(body);right.grid(row=0,column=1,sticky='nsew')
        inner=self.frame(right);inner.pack(fill='both',expand=True,padx=19,pady=13)
        h=self.frame(inner);h.pack(fill='x')
        self.line_label=self.label(h,'',17,LIGHT,True);self.line_label.pack(side='left')
        tk.Checkbutton(h,text='Enabled',variable=self.on,font=('Segoe UI',-14,'bold'),selectcolor=FIELD,activeforeground=ACCENT,activebackground=PANEL,
                        bg=PANEL,fg=ACCENT,highlightthickness=0).pack(side='right')
        controls=self.frame(inner);controls.pack(fill='x',pady=(10,2))
        controls.columnconfigure(0,weight=1)
        self.label(controls,'Trigger',12,MUTED,True).grid(row=0,column=0,sticky='w',pady=(0,4))
        self.label(controls,'Seconds',12,MUTED,True).grid(row=0,column=1,sticky='w',padx=(14,0),pady=(0,4))
        self.trigger=ttk.Combobox(controls,values=list(EVENTS.values()),state='readonly',textvariable=self.event,font=('Segoe UI',-14))
        self.trigger.grid(row=1,column=0,sticky='ew')
        self.trigger.bind('<<ComboboxSelected>>',lambda e:self.trigger.selection_clear())
        self.time_box=tk.Spinbox(controls,from_=1,to=25,increment=.5,textvariable=self.seconds,width=7,relief='flat',bg=FIELD,
                                fg=LIGHT,buttonbackground=BUTTON,insertbackground=LIGHT,font=('Segoe UI',-15),highlightthickness=1,highlightbackground=BORDER)
        self.time_box.grid(row=1,column=1,padx=(14,0),sticky='ns')
        self.hint=self.label(inner,'',12,MUTED);self.hint.pack(fill='x',pady=(3,9))
        linebar=self.frame(inner);linebar.pack(fill='x',pady=(0,5))
        self.label(linebar,'Overhead message',13,LIGHT,True).pack(side='left')
        self.count=self.label(linebar,'',12,MUTED);self.count.pack(side='right')
        self.text=tk.Text(inner,width=2,height=2,undo=True,wrap='word',font=('Segoe UI',-17),padx=12,pady=10,
                          fg=LIGHT,bg=FIELD,insertbackground=ACCENT,bd=0,highlightthickness=1,highlightbackground=BORDER,highlightcolor=ACCENT)
        self.text.pack(fill='both',expand=True)
        a=self.frame(inner);a.pack(fill='x',pady=(12,4))
        self.label(a,'Voice clip',13,LIGHT,True).pack(side='left')
        self.sound_toggle=tk.Checkbutton(a,text='Play clip',variable=self.voice_on,font=('Segoe UI',-13,'bold'),selectcolor=FIELD,
                    bg=PANEL,fg=ACCENT,activebackground=PANEL,activeforeground=LIGHT,disabledforeground='#8090a8',highlightthickness=0,pady=0)
        self.sound_toggle.pack(side='right')
        self.audio_label=self.label(a,'',12,PINK)
        self.audio_label.pack(side='left',fill='x',expand=True,padx=(12,0))
        buttons=self.frame(inner);buttons.pack(fill='x',pady=(3,5))
        self.pick_btn=self.button(buttons,'Add audio',self.pick)
        self.rec_btn=self.button(buttons,'Record mic',self.record,PINK)
        self.play_btn=self.button(buttons,'Preview',self.preview)
        self.clear_btn=self.button(buttons,'Remove',self.clear)
        for j,w in enumerate((self.pick_btn,self.rec_btn,self.play_btn,self.clear_btn)):
            buttons.columnconfigure(j,weight=1,uniform='clip')
            w.config(padx=0)
            w.grid(row=0,column=j,sticky='ew',padx=(0,5 if j<3 else 0))
        self.label(inner,'Optional   /   MP3, WAV, OGG or M4A up to 5 MB. Clips save inside the game.',12,MUTED,wraplength=478,justify='left').pack(fill='x')


    def notify(self,s,good=False):
        self.status.config(text=s,fg=ACCENT if good else MUTED)
    def error(self,exc):
        messagebox.showerror('Lane Splitter NPC Editor',str(exc),parent=self.root)
    def title(self):
        self.root.title(('•  ' if self.dirty else '')+'Lane Splitter   /   NPC Editor'+('     '+str(self.path) if self.path else ''))
    def idle(self):
        if self.recording:
            self.notify('Recording now. Click Stop recording before leaving this line.')
            return False
        return True
    def typed(self,_=None):
        if self.text.edit_modified():
            self.text.edit_modified(False)
            self.mark()
    def current(self):
        return self.cfg['lines'][self.index]
    def line_text(self):
        return self.text.get('1.0','end-1c')
    def event_key(self):
        return next(k for k,v in EVENTS.items() if v==self.event.get())
    def mark(self,*_):
        if self.updating:return
        if not self.dirty:
            self.dirty=True
            self.title()
            self.notify('Unsaved changes. Save and reload the game to try them.')
        self.refresh()
    def refresh(self):
        self.hint.config(text=HINTS[self.event_key()])
        n=len(self.line_text())
        self.count.config(text=f'{n} / 160',fg=PINK if n>160 else MUTED)
        self.vol_label.config(text=f'{self.volume.get()}%')
        self.spawn_label.config(text=f'{self.density.get()}%')
        line=self.current()
        name=line['file']
        if len(name)>39:name=name[:18]+'…'+name[-18:]
        self.audio_label.config(text=name if line['audio'] else 'Text only')
        state='normal' if line['audio'] and not self.recording else 'disabled'
        self.sound_toggle.config(state=state)
        self.play_btn.config(state=state)
        self.clear_btn.config(state=state)
        self.pick_btn.config(state='disabled' if self.recording else 'normal')
        self.save_btn.config(state='disabled' if self.recording else 'normal')
        self.total.config(text='%02d / 64'%len(self.cfg['lines']))
        self.line_label.config(text='Line %02d'%(self.index+1))
    def fill_list(self):
        self.list.delete(0,tk.END)
        for i,r in enumerate(self.cfg['lines']):
            suffix='   off' if not r['enabled'] else (('   ♫' if r['play'] else '   muted') if r['audio'] else '')
            self.list.insert(tk.END,'  %02d    %s%s'%(i+1,EVENTS[r['event']],suffix))
            if not r['enabled']:self.list.itemconfigure(i,fg='#8e9cac')
        self.reselect()
    def reselect(self):
        self.list.selection_clear(0,tk.END)
        self.list.selection_set(self.index)
        self.list.activate(self.index)
        self.list.see(self.index)
    def display(self,i):
        self.updating=True
        self.index=i
        r=self.current()
        self.event.set(EVENTS[r['event']])
        self.seconds.set(str(r['seconds']))
        self.on.set(r['enabled'])
        self.voice_on.set(r['play'])
        self.text.delete('1.0','end')
        self.text.insert('1.0',r['text'])
        self.text.edit_reset()
        self.text.edit_modified(False)
        self.fill_list()
        self.refresh()
        self.updating=False
    def collect(self):
        if not self.idle():return False
        self.stop_preview()
        try:secs=float(self.seconds.get())
        except ValueError:secs=-1
        if not number(secs,1,25):
            self.error('Use a duration from 1 to 25 seconds.')
            self.time_box.focus_set()
            return False
        self.current().update(text=self.line_text(),event=self.event_key(),enabled=bool(self.on.get()),play=bool(self.voice_on.get()),seconds=int(secs) if secs.is_integer() else secs)
        self.cfg.update(density=self.density.get(),volume=1 if self.volume.get()==100 else self.volume.get()/100)
        return True
    def select(self,e=None):
        selected=self.list.curselection()
        if not selected or selected[0]==self.index:return
        if not self.collect():
            self.reselect()
            return
        self.display(selected[0])
    def add(self,copy=False):
        if not self.collect():return
        if len(self.cfg['lines'])==64:
            self.error('You can use up to 64 lines.')
            return
        item=dict(self.current()) if copy else row(self.event_key())
        self.cfg['lines'].insert(self.index+1,item)
        self.display(self.index+1)
        self.mark()
        self.text.focus_set()
        self.text.tag_add('sel','1.0','end')
    def remove(self):
        if not self.idle():return
        if len(self.cfg['lines'])==1:
            self.notify('Keep one line. Uncheck Enabled to disable it.')
            return
        if not messagebox.askyesno('Delete line','Delete this dialogue line and its attached clip?',parent=self.root):return
        self.stop_preview()
        self.cfg['lines'].pop(self.index)
        self.display(min(self.index,len(self.cfg['lines'])-1))
        self.mark()
    def choose(self):
        if not self.idle():return
        self.stop_preview()
        path=filedialog.askopenfilename(title='Choose the Lane Splitter game',parent=self.root,
            initialdir=str(self.path.parent if self.path else Path(__file__).resolve().parent),
            filetypes=(('Game HTML','*.html *.htm'),))
        if path:self.open_path(path)
    def open_path(self,path):
        try:
            path=Path(path).absolute()
            data=read_game(path)
            cfg=read_config(data)
            if self.dirty and not messagebox.askyesno('Open game','Discard unsaved changes and open this game?',parent=self.root):return
            self.fingerprint=digest(data)
            self.cfg,self.path=cfg,path
            self.updating=True
            self.density.set(round(cfg['density']))
            self.volume.set(round(100*cfg['volume']))
            self.source.config(text=('…'+path.name[-31:] if len(path.name)>32 else path.name))
            self.dirty=False
            self.display(0)
            self.title()
            self.notify('Loaded. Each save makes a backup beside the game.' if START in data else 'Ready to install kid NPCs. Click Save to game to apply the mod.',True)
            return True
        except Exception as exc:self.error(exc)
        return False
    def save(self):
        if not self.collect():return False
        self.fill_list()
        try:
            validate(self.cfg)
            if not self.path:
                file=filedialog.askopenfilename(title='Game to update with these lines',parent=self.root,filetypes=(('Game HTML','*.html *.htm'),))
                if not file:return False
                path=Path(file).absolute()
                old=read_game(path)
                read_config(old)
                if START in old and not messagebox.askyesno('Replace dialogue','This game already contains NPC lines. Replace them with the lines in this window? A backup will be saved.',parent=self.root):return False
                fingerprint=digest(old)
            else:
                path=self.path
                fingerprint=self.fingerprint
            self.root.config(cursor='watch')
            self.notify('Checking the file and saving your changes…')
            self.root.update_idletasks()
            fingerprint,backup=save_game(path,self.cfg,fingerprint)
            self.path,self.fingerprint=path,fingerprint
            self.dirty=False
            self.source.config(text=path.name)
            self.title()
            self.notify('Saved. Reload the game. Backup in the same folder.\n'+backup.name if backup else 'This game already has these settings.',True)
            return True
        except Exception as exc:
            self.notify('Save failed. Your edits are still in this window.')
            self.error(exc)
            return False
        finally:self.root.config(cursor='')
    def pick(self):
        if not self.idle():return
        self.stop_preview()
        p=filedialog.askopenfilename(title='Choose a voice clip',parent=self.root,filetypes=(('Audio files','*.wav *.mp3 *.ogg *.m4a'),))
        if not p:return
        try:
            self.current().update(load_sound(p))
            self.voice_on.set(True)
            self.current()['play']=True
            self.mark()
            self.fill_list()
        except Exception as exc:self.error(exc)
    def clear(self):
        if not self.idle():return
        self.stop_preview()
        self.current().update(audio='',file='')
        self.mark()
        self.fill_list()
    def folder(self):
        if self.work is None:self.work=tempfile.TemporaryDirectory(prefix='lane-npc-')
        return Path(self.work.name)
    def stop_preview(self):
        if self.play_timer is not None:
            self.root.after_cancel(self.play_timer)
            self.play_timer=None
        if self.playing:
            mci('close laneplay',True)
            self.playing=False
            self.play_btn.config(text='Preview')
    def monitor(self):
        self.play_timer=None
        if self.playing and mci('status laneplay mode',True)=='playing':
            self.play_timer=self.root.after(160,self.monitor)
        else:self.stop_preview()
    def preview(self):
        if not self.idle():return
        if self.playing:return self.stop_preview()
        try:
            data,ext=unpack_sound(self.current())
            file=self.folder()/('preview'+ext)
            file.write_bytes(data)
            kind='waveaudio' if ext=='.wav' else 'mpegvideo'
            mci(f'open "{file}" type {kind} alias laneplay')
            self.playing=True
            mci('setaudio laneplay volume to %d'%(self.volume.get()*10),True)
            mci('play laneplay')
            self.play_btn.config(text='Stop')
            self.play_timer=self.root.after(180,self.monitor)
        except Exception as exc:
            self.stop_preview()
            self.error('Windows could not preview this clip. Try a WAV or MP3.\n\n'+str(exc))
    def record(self):
        if self.recording:
            self.finish_record()
            return
        self.stop_preview()
        try:
            self.rec_file=self.folder()/('take-'+str(time.time_ns())+'.wav')
            mci('open new type waveaudio alias lanetake')
            mci('set lanetake time format milliseconds')
            mci('set lanetake channels 1 samplespersec 22050 bitspersample 16 alignment 2 bytespersec 44100',True)
            mci('record lanetake')
            self.recording=True
            self.rec_btn.config(text='Stop recording')
            self.refresh()
            self.started=time.monotonic()
            self.record_tick()
        except Exception as exc:
            mci('close lanetake',True)
            self.recording=False
            self.error('Could not start recording. Check the microphone and Windows permissions, or use Add audio.\n\n'+str(exc))
    def record_tick(self):
        self.timer=None
        if not self.recording:return
        left=math.ceil(20-(time.monotonic()-self.started))
        if left<=0:
            self.finish_record()
            return
        self.notify('Recording from the microphone   /   %s seconds left. Click Stop recording when done.'%left)
        self.timer=self.root.after(200,self.record_tick)
    def finish_record(self):
        if not self.recording:return
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer=None
        self.recording=False
        try:
            try:
                mci('stop lanetake')
                mci(f'save lanetake "{self.rec_file}"')
            finally:mci('close lanetake',True)
            sound=load_sound(self.rec_file)
            sound['file']='Voice recording.wav'
            self.current().update(sound)
            self.voice_on.set(True)
            self.current()['play']=True
            self.mark()
            self.fill_list()
            self.notify('Recording attached. Preview it, then save to the game.',True)
        except Exception as exc:
            self.notify('Recording was not attached.')
            self.error('Could not save this recording. Try Add audio instead.\n\n'+str(exc))
        finally:
            self.rec_btn.config(text='Record mic')
            self.refresh()
    def close(self):
        if self.recording:self.finish_record()
        self.stop_preview()
        if self.dirty:
            action=messagebox.askyesnocancel('Lane Splitter','Save changes to the game before closing?',parent=self.root)
            if action is None or action and not self.save():return
        if self.work:
            try:self.work.cleanup()
            except OSError:pass
        self.root.destroy()

def main():
    if sys.platform=='win32':
        try:ctypes.windll.user32.SetProcessDPIAware()
        except Exception:pass
    root=tk.Tk()
    folder=Path(__file__).resolve().parent
    choices=[folder/'lane-splitter.html',folder/'games'/'lane-splitter.html']
    initial=Path(sys.argv[1]) if len(sys.argv)>1 else next((p for p in choices if p.is_file()),None)
    app=Editor(root,initial)
    root.mainloop()

if __name__=='__main__':
    main()
