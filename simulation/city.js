// Browser presentation and navigation only. Python validates field and cyber actions.
"use strict";
const canvas=document.querySelector("canvas"), c=canvas.getContext("2d");
const panel=document.querySelector("#panel"), hint=document.querySelector("#hint");
const city=world.place==="city", sites=world.sites, people=world.people;
const me=world.operators[world.operator], local=sites.find(v=>v[0]===world.place);
const blocks=[], stops=[], keys=new Set();
let route=[], target=null, near=null, walking=false, direction=1, active=null;
const player={x:550,y:630};
const rect=(x,y,w,h,color)=>{c.fillStyle=color;c.fillRect(x,y,w,h)};
function poly(color,...points){
 c.beginPath();c.moveTo(...points[0]);for(const p of points.slice(1))c.lineTo(...p);
 c.closePath();c.fillStyle=color;c.fill();
}
function oval(x,y,w,h,color){c.fillStyle=color;c.beginPath();c.ellipse(x,y,w,h,0,0,Math.PI*2);c.fill()}
function text(t,x,y,size,color="#eef9ff"){
 c.fillStyle=color;c.textAlign="center";c.font="bold "+size+"px 'Segoe UI', sans-serif";c.fillText(t,x,y);
}
function box(x,y,w,h,d,face,top,side="#192c40"){
 rect(x,y-h,w,h,face);
 poly(side,[x+w,y],[x+w+d,y-d],[x+w+d,y-h-d],[x+w,y-h]);
 poly(top,[x,y-h],[x+d,y-h-d],[x+w+d,y-h-d],[x+w,y-h]);
}
function tree(x,y){
 oval(x+7,y,17,6,"#0a1a2866");rect(x-3,y-22,6,22,"#745952");
 oval(x,y-26,15,20,"#15515a");oval(x-3,y-32,12,16,"#238074");oval(x-6,y-38,7,9,"#53ae85");
}
function actor(x,y,coat,skin,hair,step,flip,scale=1){
 c.save();c.translate(x,y);c.scale(flip*scale,scale);oval(0,0,13,4,"#091e3177");
 for(const side of [-1,1]){
  const offset=side*step;
  rect(side*4-3,-14,6,12+offset,"#142639");rect(side*4-3,-4+offset,8,4,"#101a29");
  rect(side*10-3,-25-offset,6,11,coat);rect(side*10-2,-15-offset,5,5,skin);
 }
 c.translate(0,-Math.abs(step)*.4);
 rect(-8,-27,16,15,coat);rect(-8,-15,16,3,"#213349");rect(1,-24,4,5,"#f0fcf8");
 if(hair===2)rect(-12,-38,22,14,"#192133");
 rect(-8,-40,17,14,skin);rect(0,-34,2,3,"#202433");rect(6,-34,2,3,"#202433");
 if(hair===0){oval(-2,-41,12,7,"#232235");oval(-7,-46,6,5,"#232235")}
 if(hair===1){rect(-9,-44,17,7,"#312932");rect(-10,-41,5,10,"#312932")}
 if(hair===2){rect(-10,-44,20,7,"#192133");rect(-10,-40,6,14,"#192133")}
 if(hair===3){rect(-9,-44,18,8,"#273452");rect(-8,-39,21,3,coat)}
 c.restore();
}
function building(site,x,y){
 const [id,name,sign,color,floors]=site;
 const w=id==="hq"?200:184, l=x-w/2, h=24+floors*21;
 poly("#06182266",[l,y],[l+44,y-54],[l+w+57,y-40],[l+w+26,y+7]);
 box(l,y,w,h,23,"#334d65","#7d9bac","#1e334b");
 for(let j=0;j<floors;j++){
  const yy=y-h+9+j*20;
  rect(l+6,yy,w-12,14,"#142d42");
  for(let i=0;i<10;i++){
   rect(l+10+i*(w-18)/10,yy+2,(w-18)/10-4,9,(i+j*3)%5===0?"#ffe09a":(i+j)%3===0?color:"#437390");
  }
 }
 if(id==="bank"){
  for(let i=0;i<5;i++)rect(l+7+i*41,y-h+5,9,h-5,"#ccbb96");
  poly("#ebd29c",[l-7,y-h],[x,y-h-23],[l+w+7,y-h]);
 }else if(id==="hospital"){
  rect(x-19,y-h-28,38,27,"#eef6ee");rect(x-4,y-h-25,8,20,"#eb4757");rect(x-10,y-h-19,20,8,"#eb4757");
 }else if(id==="data"){
  for(let i=0;i<4;i++){box(l+12+i*42,y-h-6,32,12,9,"#506473","#92adbd");oval(l+32+i*42,y-h-22,9,4,"#23384a")}
 }else if(id==="noc"||id==="soc"){
  for(let i=0;i<2;i++){let px=x-45+i*90;rect(px,y-h-38,3,32,"#adcadd");oval(px,y-h-35,12,6,"#d1ebfa");rect(px,y-h-45,3,10,color)}
 }else if(id==="campus"){
  rect(l+14,y-h-18,w-9,15,"#377567");for(let i=0;i<6;i++)oval(l+29+i*28,y-h-15,9,9,"#6bb888");
 }else{
  box(l+26,y-h-6,w-54,12,11,"#3e5b72","#93b2c5");
  if(id==="hq"){rect(x,y-h-48,3,32,"#b2cdde");rect(x+3,y-h-49,31,16,color)}
 }
 rect(l,y-h,w,4,color);rect(x-58,y-53,116,22,"#0d2136");text(sign,x,y-37,15,color);
 rect(x-23,y-29,46,29,"#122535");rect(x-18,y-25,16,25,color);rect(x+2,y-25,16,25,color);
 rect(x-29,y-4,58,5,"#b0c9d4");
 if(world.cleared.includes(id)){oval(l+13,y-17,11,11,"#51eac1");text("✓",l+13,y-12,16,"#133544")}
}
function street(){
 rect(0,0,1100,800,"#294052");
 for(let j=0;j<3;j++){
  const y=190+j*245;
  for(let x=0;x<1100;x+=38)rect(x,y+72,19,3,"#bbbeae");
  for(let i=0;i<3;i++){
   const x=205+i*345;
   rect(x-139,y-156,278,202,"#8299a5");rect(x-135,y-152,270,193,"#54727e");
   rect(x-129,y-147,258,164,"#38666a");rect(x-32,y,64,43,"#92a7a9");
   for(const a of [-120,125]){tree(x+a,y+12);tree(x+a,y-71)}
   for(let n=0;n<6;n++)rect(x-17+n*6,y+49,3,48,"#99abb2");
   building(sites[j*3+i],x,y);
  }
 }
 for(const x of [377,722]){
  for(let y=0;y<800;y+=34)rect(x,y,2,16,"#d5c88c");
  for(const y of [145,397,580]){
   box(x-26,y,15,29,4,"#7994a5","#bed6e0");rect(x-24,y-22,11,11,"#25485c");
   rect(x-24,y-4,11,3,"#e78a72");
  }
 }
 for(const [x,y] of [[85,250],[910,498],[452,742],[628,250]]){
  box(x,y,42,12,7,"#1d6773","#3c94a7");box(x+9,y-12,23,7,6,"#18354b","#86b6ca");
  for(const dx of [7,34])oval(x+dx,y,5,5,"#101e32");
 }
}
function room(){
 const [id,name,sign,color]=local;
 rect(0,0,1100,800,"#102433");
 rect(66,66,968,660,"#273d52");
 for(let i=0;i<15;i++)for(let j=0;j<9;j++)rect(85+i*62,166+j*60,60,58,(i+j)%2?"#365469":"#38576c");
 rect(66,65,968,99,"#1b3047");rect(66,157,968,6,color);text(name.toUpperCase(),550,123,30,color);
 for(let i=0;i<6;i++){rect(90+i*150,177,106,38,"#21394c");rect(93+i*150,180,100,30,"#68a8bb")}
 for(const x of [130,865]){
  if(id==="data"||id==="noc"){
   for(let j=0;j<3;j++){box(x+j*37,320,31,90,8,"#122733","#54758a");for(let n=0;n<8;n++)rect(x+5+j*37,239+n*10,20,3,n%3?color:"#709092")}
  }else if(id==="hospital"){
   box(x,315,110,30,29,"#a4bcc8","#e7f2ee");rect(x+24,265,50,20,"#61bbbc");rect(x+90,263,18,16,"white");
  }else if(id==="bank"||id==="grc"){
   box(x,315,108,76,15,"#57717d","#96acb7");
   for(let i=0;i<3;i++)for(let j=0;j<3;j++){rect(x+5+i*34,244+j*23,30,20,"#304756");rect(x+12+i*34,251+j*23,10,3,color)}
  }else{
   box(x,308,105,24,16,"#284058","#678e9d");
   for(let i=0;i<3;i++){rect(x+7+i*32,248,30,33,"#132637");rect(x+10+i*32,252,24,23,color)}
  }
 }
 for(let i=0;i<3;i++){
  rect(390+i*110,240,102,83,"#101e30");rect(396+i*110,246,90,71,"#194259");
  for(let j=0;j<8;j++)rect(401+i*110+j*10,305-j*4%32,6,7+j*4%32,color);
 }
 box(364,378,370,38,22,"#162f46","#668699");rect(369,344,360,3,color);
 text("OPERATIONS DESK",550,369,17,color);
 for(const x of [155,855]){
  box(x,593,90,35,28,"#224158","#648699");box(x,550,90,20,12,"#335877",color);tree(x+45,652);
 }
 rect(480,690,140,26,"#12283a");text("↓ EXIT",550,710,18,color);
}

const form=document.querySelector("form");
function stopAt(x,y,name,action){stops.push({x,y,name,action})}
if(city){
 sites.forEach(([id,name],i)=>{
  let x=205+(i%3)*345,y=190+Math.floor(i/3)*245;
  blocks.push([x-139,y-153,x+139,y+12]);
  stopAt(x,y+30,name,"enter "+id);
  if(world.outside===id){player.x=x;player.y=y+39}
 });
 for(const x of [377,722])for(const y of [145,397,580])blocks.push([x-34,y-38,x,y+4]);
 for(const [x,y] of [[85,250],[910,498],[452,742],[628,250]])blocks.push([x-6,y-25,x+55,y+6]);
}else{
 blocks.push([345,215,757,389],[115,220,260,330],[850,220,999,330],
             [142,515,264,663],[841,515,960,663]);
 people.forEach(([name],i)=>stopAt((i?790:315)+(world.turn%3-1)*32,500,name,"talk "+i));
 stopAt(550,420,"Inspect workstation","desk");
 stopAt(550,675,"Return to city","leave");
 if(world.beside!==null){
  player.x=stops[world.beside].x+32;player.y=520;
 }
}
function free(x,y){
 if(city?x<16||y<18||x>1080||y>785:x<97||y<224||x>1003||y>685)return false;
 return !blocks.some(([a,b,d,e])=>x>=a&&x<=d&&y>=b&&y<=e);
}
// Shortest path on a ten-pixel navigation grid. Followers never cut wall corners.
function path(from,to){
 const key=(x,y)=>x+y*1200;
 const start={x:Math.round(from.x/10)*10,y:Math.round(from.y/10)*10};
 const queue=[start],seen=new Set();
 for(let n=0;n<queue.length;n++){
  const p=queue[n];
  if(Math.hypot(p.x-to.x,p.y-to.y)<10){
   const result=[];
   for(let a=p;a;a=a.parent) result.push(a);
   return result.reverse();
  }
  for(const [dx,dy] of [[10,0],[-10,0],[0,10],[0,-10]]){
   const x=p.x+dx,y=p.y+dy,id=key(x,y);
   if(!seen.has(id)&&free(x,y)){
    seen.add(id);queue.push({x,y,parent:p});
   }
  }
 }
 return [];
}
function go(s){
 route=path(player,s);target=route.length?s:null;
 if(!target)hint.textContent="Route blocked. Choose another destination.";
}
function submit(value){
 const input=document.createElement("input"); input.type="hidden";input.name="action";input.value=value;
 form.append(input);form.submit();
}
function el(tag,txt,parent=panel){
 const e=document.createElement(tag);e.textContent=txt;parent.append(e);return e;
}
function btn(label,fn,primary=false,parent=panel){
 const b=el("button",label,parent);b.type="button";b.onclick=fn;if(primary)b.className="primary";return b;
}
function roster(){
 panel.replaceChildren();
 el("p","Choose your operator. Each shares this campaign’s progress.");
 world.operators.forEach(([name,role,color,skin,hair],i)=>{
  const b=btn("",()=>submit("pick "+i));b.className="badge";
  const icon=el("canvas","",b);icon.width=44;icon.height=58;icon.style.width="44px";
  const cc=icon.getContext("2d");cc.drawImage(portraits[i],0,0);
  const title=el("div",name,b);el("small",role,title);
 });
}
function inspect(){
 if(!near)return;
 if(near.action==="desk"){
  active=near;drawPanel();
 }else submit(near.action);
}
function drawPanel(){
 if(!me)return roster();
 panel.replaceChildren();
 const badge=el("div","",panel);badge.className="badge";
 const face=el("canvas","",badge);face.width=44;face.height=58;face.style.width="44px";
 face.getContext("2d").drawImage(portraits[world.operator],0,0);
 const title=el("div",me[0],badge);el("small",me[1],title);
 if(city){
  el("p",world.cleared.length===9?"All nine checks complete. Return to HQ for the incident debrief.":"Visit each site, speak to its lead and complete the field check.");
 }else{
  people.forEach(([name,role,line],i)=>{
   if(world.met.includes(world.place+i)){
    el("h2",name+" · "+role);el("p","“"+line+"”");
   }
  });
  if(world.cleared.includes(world.place))el("small","✓ SITE CHECK COMPLETE");
  else if(world.met.includes(world.place+"0")){
   el("h2",world.task[0]);
   world.task[1].forEach((a,i)=>btn(a,()=>submit("answer "+i)));
  }else el("p","Speak to "+people[0][0]+" for the site check.");
  if(active){
   el("small",world.task[2]);el("pre",world.task[3]);
   for(const [command,label] of Object.entries(world.commands))btn(label,()=>submit(command),true);
   const a=el("a","Use operations desk ↗");a.href=document.querySelector("header a").href;a.className="desk";
  }
 }
 el("small",city?"CITY DIRECTORY":"WALK TO");
 stops.forEach(s=>btn((world.cleared.includes(s.action.slice(6))?"✓ ":"")+s.name,()=>go(s)));
 btn("Switch operator",roster);
}
const background=document.createElement("canvas");
background.width=1100;background.height=800;
if(city)street();else room();
background.getContext("2d").drawImage(canvas,0,0);
const portraits=world.operators.map(([name,role,color,skin,hair])=>{
 const image=document.createElement("canvas");image.width=44;image.height=58;
 rect(0,0,44,58,"#102131");actor(22,54,color,skin,hair,0,1);
 image.getContext("2d").drawImage(canvas,0,0,44,58,0,0,44,58);return image;
});
drawPanel();
function update(dt){
 if(!me)return;
 const held=(a,b)=>Number(keys.has(a)||keys.has(b));
 let dx=held("d","arrowright")-held("a","arrowleft");
 let dy=held("s","arrowdown")-held("w","arrowup");
 let speed=(keys.has("shift")||route.length?315:180)*dt;
 if(dx||dy){target=null;route=[]}
 else if(route.length){
  dx=route[0].x-player.x;dy=route[0].y-player.y;
  if(Math.hypot(dx,dy)<=speed){speed=Math.hypot(dx,dy);route.shift()}
 }
 const length=Math.hypot(dx,dy);
 walking=length>0;
 if(walking){
  if(dx)direction=Math.sign(dx);
  const x=player.x+speed*dx/length,y=player.y+speed*dy/length;
  if(free(x,player.y))player.x=x;
  if(free(player.x,y))player.y=y;
 }
 near=stops.find(s=>Math.hypot(s.x-player.x,s.y-player.y)<48);
 if(target&&!route.length){
  const at=target;target=null;
  if(at===near)inspect();
 }
}
function draw(t){
 c.drawImage(background,0,0);
 if(!city){
  people.forEach(([name,role],i)=>{
   const s=stops[i],v=(sites.indexOf(local)+i)%4;
   const shift=Math.sin(t/1200+i)*11;
   actor(s.x+shift,s.y-20,i?"#f4af64":local[3],world.operators[v][3],v,Math.sin(t/220)*1.6, i?-1:1,1.4);
   rect(s.x-100,s.y-121,200,30,"#081926ed");text(name,s.x,s.y-100,17);
  });
 }
 for(let i=0;i<route.length;i+=3)oval(route[i].x,route[i].y,3,3,"#a8ffe1");
 for(const s of stops){
  const close=near===s, y=s.y-8+Math.sin(t/500)*3;
  poly(close?"#ffdb83":"#56efcd",[s.x-7,y-7],[s.x+7,y-7],[s.x,y]);
 }
 if(me){
  oval(player.x,player.y,19,7,"#52efc6");actor(player.x,player.y,me[2],me[3],me[4],walking?Math.sin(t/75)*3:0,direction,city?1.06:1.45);
 }
 hint.textContent=!me?"Select an operator to start patrol":target?"Walking to "+target.name:near?"E  /  "+near.name:"WASD · Walk     Shift · Run     E · Interact";
}
canvas.onclick=e=>{
 if(!me)return;
 const r=canvas.getBoundingClientRect(),x=(e.clientX-r.left)*1100/r.width,y=(e.clientY-r.top)*800/r.height;
 const destination=stops.find(s=>Math.abs(x-s.x)<(city?137:102)&&y>=s.y-(city?184:128)&&y<=s.y+40);
 if(destination)go(destination);
 else if(free(x,y)){route=path(player,{x,y});target=null}
};
window.addEventListener("keydown",e=>{
 const k=e.key.toLowerCase();
 if(k==="e"&&!e.repeat&&me)inspect();
 if(k.startsWith("arrow"))e.preventDefault();
 keys.add(k);
});
window.addEventListener("keyup",e=>keys.delete(e.key.toLowerCase()));
window.addEventListener("blur",()=>keys.clear());
let last=0;
function frame(t){
 if(t-last>=30){update(Math.min((t-last)/1000,.06));draw(t);last=t}
 requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
