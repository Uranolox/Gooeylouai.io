'use strict';
// Lane Splitter optional account service. Use only the shareable edition here.
// Node 20+ with no external dependencies. Serve behind HTTPS outside localhost.
const http=require('node:http'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const hex=n=>crypto.randomBytes(n).toString('hex');
const digest=v=>crypto.createHash('sha256').update(v).digest('hex');
const alphabet=/^[a-f0-9]{32}$/;
const htmlSafe=t=>String(t).replace(/[&<>"']/g,s=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[s]));
const textPage=(heading,msg,form=false)=>'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Lane Splitter</title><style>'+
'*{box-sizing:border-box}body{margin:0;min-height:100dvh;display:grid;place-items:center;background:radial-gradient(ellipse at 75% -10%,#482643,transparent 61%),#0b1020;color:#fff;padding:18px;font:500 16px/1.45 system-ui}main{width:min(100%,440px);padding:clamp(21px,5vw,36px);background:linear-gradient(115deg,#1d2334,#111421);border:1px solid #ffffff2b;border-top:5px solid #d8ff37;border-radius:12px;box-shadow:0 21px 66px #04051288}strong,h1{font:italic 950 21px/1 Arial,sans-serif;text-transform:uppercase;letter-spacing:-.05em}h1{font-size:clamp(27px,5.6vw,37px);margin:25px 0 10px}b{color:#d8ff37}p{color:#cbd3e4;margin:12px 0 25px}label{display:block;font-weight:650;font-size:14px}button,input{padding:13px 14px;border:1px solid #ffffff37;color:inherit;background:#080d19;display:block;width:100%;border-radius:6px;font:inherit;margin:7px 0 13px}button,a{color:#121725;background:#d8ff37;font-weight:850;cursor:pointer}a{display:inline-block;text-decoration:none;border-radius:6px;padding:10px 14px}input:focus{outline:2px solid #d8ff37}</style></head><body><main><strong>Lane <b>Splitter</b></strong><h1>'+htmlSafe(heading)+'</h1><p>'+htmlSafe(msg)+'</p>'+
(form?'<form method="post" action="/ls/login"><label>Player pass<input type="password" name="pass" required maxlength="64" autocomplete="current-password" placeholder="Enter your pass" spellcheck="false"></label><button type="submit">Play Lane Splitter</button></form><small hidden id="extra">If sign-in loops, <a target="_blank" rel="noopener" href="/games/lane-splitter.html">open in a new tab</a></small><script>if(window!==top)document.getElementById("extra").hidden=false</script>':'<a href="/games/lane-splitter.html">Check again</a>')+'</main></body></html>';

// A static homepage can keep its existing games/lane-splitter.html link.
// The launcher has no player session, game code or signing credentials.
const gamePath='/games/lane-splitter.html';
function secureOrigin(raw){
 const u=new URL(raw);
 if(u.username||u.password||u.pathname!=='/'||u.search||u.hash||
  (u.protocol!=='https:'&&!(u.protocol==='http:'&&['127.0.0.1','localhost','[::1]'].includes(u.hostname))))throw Error('Expected an HTTPS origin or local test URL.');
 return u.origin
}
function launcher(server,site){
 const target=new URL(gamePath,secureOrigin(server)).href;
 return '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Lane Splitter</title>'+
 '<meta name="referrer" content="no-referrer"><meta name="viewport" content="width=device-width,initial-scale=1"><style>'+
 '*{box-sizing:border-box}body{margin:0;display:grid;place-items:center;min-height:100dvh;color:white;background:radial-gradient(ellipse at 75% -10%,#482643,transparent 61%),#0b1020;font:500 16px system-ui}main{padding:30px;text-align:center}h1{font:italic 1000 clamp(30px,7vw,72px)/1 system-ui;letter-spacing:-.06em;margin:0 0 20px}b{color:#d8ff37}a{display:inline-block;background:#d8ff37;border-radius:8px;padding:15px 24px;color:#111422;font-weight:800;text-decoration:none}p{color:#d4dbea;font-size:15px}</style></head>'+
 '<body><main><h1>LANE <b>SPLITTER</b></h1><a href="'+htmlSafe(target)+'" target="_blank" rel="noopener noreferrer">Play Lane Splitter &#8599;</a><p>Use your player pass to enter.</p></main>'+
 '<script>const u=new URL('+JSON.stringify(target)+');if(/^#room=[a-z0-9]{3,8}$/i.test(location.hash))u.hash=location.hash;document.querySelector("a").href=u.href;'+
 'if(location.origin!==u.origin&&(top===self||location.origin==='+JSON.stringify(site)+'))location.replace(u.href);</script></body></html>'
}
function build(options={}){
 const site=(options.site||process.env.LS_SITE)?secureOrigin(options.site||process.env.LS_SITE):'';
 const address=(options.address||process.env.LS_ORIGIN)?secureOrigin(options.address||process.env.LS_ORIGIN):'';
 const game=fs.readFileSync(options.game||path.join(__dirname,'lane-splitter-earth.html'),'utf8');
 if(!game.includes('const privateKey=null,publicKey="')||game.includes('eyJhbGciOi')||game.includes('const privateKey="'))throw Error('Use only the matching public game.');
 const key=game.match(/const privateKey=null,publicKey="([^"]+)"/)[1];
 const signer=crypto.createPublicKey({key:Buffer.from(key,'base64'),format:'der',type:'spki'});
 const anchor='<script>window.BB_ROOM_PREFIX=',idx=game.indexOf(anchor);
 if(idx<0||!game.includes('LaneSplitter/game-ban/v1'))throw Error('Use the updated game with game bans.');
 const early=Buffer.from(game.slice(0,idx)),late=Buffer.from(game.slice(idx));
 const home=path.resolve(options.data||process.env.LS_DATA||path.join(__dirname,'storage'));
 fs.mkdirSync(home,{recursive:true,mode:0o700});
 const file=path.join(home,'players.json');
 let db=fs.existsSync(file)?JSON.parse(fs.readFileSync(file,'utf8')):{key,realm:hex(12),players:[],rules:{}};
 if(!/^[a-f0-9]{24}$/.test(db.realm)||db.key!==key||!Array.isArray(db.players)||!db.rules)throw Error('Data folder belongs to another game or is invalid. Nothing changed.');
 function commit(next){
  const tmp=path.join(home,'players-'+hex(10)+'.tmp');
  const f=fs.openSync(tmp,'wx',0o600);
  try{fs.writeFileSync(f,JSON.stringify(next));fs.fsyncSync(f)}finally{fs.closeSync(f)}
  fs.renameSync(tmp,file);db=next
 }
 if(!fs.existsSync(file))commit(db);
 const challenge=new Map(),attempts=new Map();
 function verify(msg,sig){
  if(typeof sig!=='string'||!/^[A-Za-z0-9+/]{86}==$/.test(sig))return false;
  try{return crypto.verify('sha256',Buffer.from(msg),{key:signer,dsaEncoding:'ieee-p1363'},Buffer.from(sig,'base64'))}catch{return false}
 }
 function right(r){
  return r&&typeof r.id==='string'&&alphabet.test(r.id)&&Number.isSafeInteger(r.at)&&r.at>0&&[0,1].includes(r.ban)&&
  verify(['LaneSplitter/game-ban/v1',r.id,r.at,r.ban].join('|'),r.sig)
 }
 if(!Object.entries(db.rules).every(([id,r])=>id===r.id&&right(r)))throw Error('A saved decision was invalid. Restore your data backup.');
 const makePass=label=>{
  const name=String(label||'').trim().replace(/[\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/g,'').slice(0,30);
  if(!name)throw Error('Enter a name.');
  const pass=crypto.randomBytes(20).toString('base64url'),user={id:hex(16),name,hash:digest(pass)};
  commit({...db,players:[...db.players,user]});return pass
 };
 const session=req=>{
  const m=(req.headers.cookie||'').match(/(?:^|;\s*)ls_pass=([A-Za-z0-9_-]{27})(?:;|$)/);
  if(!m)return null;
  const hash=digest(m[1]);return db.players.find(p=>p.hash===hash)
 };
 const banPage=p=>textPage('Game access blocked','This account is permanently banned from Lane Splitter. Only the owner can lift the ban. Player ref '+p.id.slice(-10).toUpperCase()+'.');
 async function route(req,res){
  const url=req.url.split('?')[0],method=req.method,post=method==='POST',get=method==='GET';
  res.setHeader('Cache-Control','private, no-store, max-age=0');
  res.setHeader('X-Content-Type-Options','nosniff');
  if(!site)res.setHeader('X-Frame-Options','SAMEORIGIN');
  res.setHeader('Content-Security-Policy',"base-uri 'self'; form-action 'self'; frame-ancestors 'self'"+(site?' '+site:''));
  const localHost=/^(?:localhost|127\.0\.0\.1|\[::1\])(?::[0-9]+)?$/.test(req.headers.host||'');
  res.setHeader('Referrer-Policy','no-referrer');
  const body=(status,type,text)=>{res.writeHead(status,{'Content-Type':type+'; charset=utf-8'});res.end(text)};
  const json=(status,x)=>body(status,'application/json',JSON.stringify({key,...x}));
  const page=(status,text)=>body(status,'text/html',text);
  const allowed=['/ls/rules','/ls/decision','/ls/challenge','/ls/desk'];
  if(allowed.includes(url)){
   res.setHeader('Access-Control-Allow-Origin','*');
   res.setHeader('Access-Control-Allow-Methods','GET, POST, OPTIONS');
   res.setHeader('Access-Control-Allow-Headers','Content-Type');
   if(method==='OPTIONS'){res.writeHead(204);return res.end()}
  }
  if(get&&url==='/ls/launcher'){
   let origin;
   try{origin=address||secureOrigin((localHost?'http://':'https://')+req.headers.host)}
   catch{return body(400,'text/plain','Invalid server address')}
   res.setHeader('Content-Disposition','attachment; filename="lane-splitter-web.html"');
   return page(200,launcher(origin,site))
  }
  if(get&&(url==='/'||url===gamePath)){
   const p=session(req);
   if(!p)return page(200,textPage('Enter the game','Use your personal pass from the game owner. You can use the same pass on another device.',true));
   if(db.rules[p.id]?.ban)return page(403,banPage(p));
   res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});
   res.write(early);res.write('<script>window.__LS_ACCOUNT__="'+p.id+'";</script>');return res.end(late)
  }
  if(get&&url==='/ls/session'){
   const p=session(req);if(!p)return json(401,{});
   return json(200,{id:p.id,realm:db.realm,denied:db.rules[p.id]?.ban===1,rows:Object.values(db.rules)})
  }
  if(get&&url==='/ls/rules')return json(200,{rows:Object.values(db.rules)});
  if(get&&url==='/ls/challenge'){
   const now=Date.now();for(const [k,t] of challenge)if(t<now)challenge.delete(k);
   if(challenge.size>=512)return json(429,{});
   const nonce=hex(16);challenge.set(nonce,now+60000);return json(200,{nonce})
  }
  if(!post||!['/login','/ls/login','/ls/decision','/ls/desk'].includes(url))return body(404,'text/plain','Not found');
  let s='';for await(const b of req){s+=b;if(s.length>4096)return json(413,{})}
  if(url==='/login'||url==='/ls/login'){
   if(req.headers['sec-fetch-site']==='cross-site'&&req.headers.origin!==(address||(localHost?'http://':'https://')+req.headers.host))return page(403,textPage('Open the game','Sign in from the game page.',true));
   const ip=req.socket.remoteAddress,now=Date.now();
   for(const [k,v] of attempts)if(v.until<now)attempts.delete(k);
   const count=attempts.get(ip)||{until:now+60000,n:0};
   if(count.n>=60)return page(429,textPage('Try again shortly','Too many incorrect passes. Please wait one minute.',true));
   const pass=new URLSearchParams(s).get('pass')?.trim()||'',hash=digest(pass);
   const p=db.players.find(v=>v.hash===hash);
   if(!p){count.n++;attempts.set(ip,count);return page(401,textPage('Check your pass','This pass was not recognized. Ask the owner for your player pass.',true))}
   if(db.rules[p.id]?.ban)return page(403,banPage(p));
   const local=address?address.startsWith('http://'):localHost;
   const flags=local?'; SameSite=Lax':site?'; SameSite=None; Partitioned; Secure':'; SameSite=Lax; Secure';
   res.setHeader('Set-Cookie','ls_pass='+pass+'; HttpOnly; Path=/; Max-Age=2592000'+flags);
   res.writeHead(303,{Location:url==='/login'?'/':gamePath});return res.end()
  }
  if(!/application\/json/i.test(req.headers['content-type']||''))return json(415,{});
  let input;try{input=JSON.parse(s)}catch{return json(400,{})}
  if(!input||typeof input!=='object')return json(400,{});
  if(url==='/ls/decision'){
   if(!right(input))return json(403,{});
   const {id,at,ban,sig}=input,prev=db.rules[id];
   if(!prev||at>prev.at||at===prev.at&&ban<prev.ban)commit({...db,rules:{...db.rules,[id]:{id,at,ban,sig}}});
   return json(200,{rule:db.rules[id]})
  }
  const {nonce,op,name,sig}=input,until=challenge.get(nonce);challenge.delete(nonce);
  if(!until||until<Date.now()||!['list','invite'].includes(op)||typeof name!=='string'||name.length>30||!verify(JSON.stringify(['LaneSplitter/desk/v1',nonce,op,name]),sig))return json(403,{});
  if(op==='invite'&&!name.trim())return json(400,{});
  const pass=op==='invite'?makePass(name):undefined;
  return json(200,{pass,realm:db.realm,players:db.players.map(({id,name})=>({id,name}))})
 }
 const server=http.createServer((req,res)=>route(req,res).catch(()=>{
  if(!res.headersSent)res.writeHead(500,{'Content-Type':'text/plain'});res.end('The account service could not complete the request.')
 }));
 server.requestTimeout=15000;server.headersTimeout=12000;
 return {server}
}
module.exports=build;
if(require.main===module){
 const {server}=build();
 const host=process.env.HOST||'127.0.0.1',port=Number(process.env.PORT||8777);
 server.listen(port,host,()=>{
  console.log('Lane Splitter account server listening on '+host+' port '+server.address().port);
  if(['localhost','127.0.0.1'].includes(host))console.log('Local address   http://'+host+':'+server.address().port);
  console.log('Keep this process running. Link the server from Game bans in the private game.')
 })
}
