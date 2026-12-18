// Exercise the actual browser navigation loop without requiring a graphics driver.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const program=fs.readFileSync("simulation/city.js","utf8");
const scenes=JSON.parse(fs.readFileSync(0,"utf8"));
const noop=()=>{};
function element(){
 return {style:{},getContext:()=>new Proxy({},{get:()=>noop}),replaceChildren:noop,append:noop,submit:noop};
}
for(const world of scenes){
 const ctx={world,document:{querySelector:element,createElement:element},window:{addEventListener:noop},requestAnimationFrame:noop,assert};
 vm.runInNewContext(program+`
 draw(100);
 if(me){
  const origin={...player};
  for(const s of stops){
   Object.assign(player,origin);
   go(s);
   assert.ok(route.length,world.place+" unreachable: "+s.name);
   for(let i=0;i<500 && route.length;i++){
    update(0.033);
    assert.ok(free(player.x,player.y),s.name+" collision");
   }
   assert.equal(near,s,world.place+" missed "+s.name);
   draw(500);
  }
  for(const from of stops) for(const to of stops)assert.ok(path(from,to).length, from.name+" to "+to.name);
 }
 `,ctx,{timeout:10000});
}
