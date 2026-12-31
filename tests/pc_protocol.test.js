'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const Core=require('../app/core.js');
const src=fs.readFileSync(path.join(__dirname,'../app/app.js'),'utf8');
const block=src.slice(src.indexOf('var reversePC='),src.indexOf('function entityDatalist()'));
function harness(respond){
 const calls=[],timers=[],storage={};
 const x={C:Object.assign({},Core,{pcRequest:(url,b)=>{calls.push({path:new URL(url).pathname,body:b});return Promise.resolve(respond(new URL(url).pathname,b));}}),window:{crypto:{getRandomValues(a){a[0]=12345678;}}},cfg:Core.normalize({haUrl:'http://192.168.1.5:8123',token:'SECRET'}),page:'settings',pcSession:null,pcUrl:'http://192.168.1.10:8765',pcCode:'87654321',ha:{states:{'light.room':{attributes:{friendly_name:'Lustr'}}},refresh:()=>Promise.resolve(),connect(){}},localStorage:{setItem(k,v){storage[k]=v;}},KEY:'config',setTimeout(fn){timers.push(fn);return fn;},clearTimeout(){},document:{getElementById(){return null;}},show(){},render(){},toast(){},err(e){throw e;},installed:[],Date,Uint32Array,Promise,JSON,console};
 vm.createContext(x);vm.runInContext(block,x);
 return {x,calls,timers,storage,flush:()=>new Promise(r=>setImmediate(r))};
}
test('reverse: TV PIN verified locally before configuration disclosure',async()=>{
 let offered=0;
 const h=harness((p,b)=>{
  if(p==='/tv/offer'){offered++;return offered===1?{pin:'0000',code:'a'.repeat(48)}:{pin:'5678',code:'a'.repeat(48)};}
  return {ok:true};
 });
 assert.equal(h.x.reverseLaunch({myhomePC:{url:'http://192.168.1.10:8765',nonce:'a'.repeat(48)}}),true);
 await h.flush();
 assert.deepEqual(h.calls.map(x=>x.path),['/tv/offer','/tv/reject']);
 assert.ok(!JSON.stringify(h.calls).includes('SECRET'));
 h.timers.shift()();await h.flush();
 const pair=h.calls.find(x=>x.path==='/tv/pair');
 assert.equal(pair.body.nonce,'a'.repeat(48));
 assert.equal(pair.body.config.token,undefined);
 assert.ok(h.x.pcSession.paired);
});
test('forward: two saves, token remains on TV, entity list refresh, disconnect',async()=>{
 let polls=0;
 const h=harness((p,b)=>{
  if(p==='/tv/poll'){polls++;if(polls<=2)return {config:{weather:'weather.test'+polls},receipt:'r'+polls};if(polls===3)return {refresh:'e1'};}
  return {ok:true};
 });
 h.x.pairPC();await h.flush();
 assert.equal(h.x.cfg.weather,'weather.test1');
 assert.equal(h.x.cfg.token,'SECRET');
 h.timers.shift()();await h.flush();
 assert.equal(h.x.cfg.weather,'weather.test2');
 assert.equal(h.calls.filter(c=>c.path==='/tv/ack').length,2);
 assert.ok(h.calls.filter(c=>c.path==='/tv/ack').every(c=>!c.body.config.token));
 h.timers.shift()();await h.flush();
 assert.equal(h.calls.find(c=>c.path==='/tv/entities').body.entities[0].id,'light.room');
 h.x.stopPC();await h.flush();assert.ok(h.calls.some(c=>c.path==='/tv/disconnect'));
});
test('navigation and settings tabs do not disconnect paired session',()=>{
 const part=src.slice(src.indexOf('function show(next)'),src.indexOf('function title('))+'\n'+src.slice(src.indexOf('function selectTab('),src.indexOf('function save()'));
 let stops=0;const ctx={page:'settings',tab:'pc',draft:{},cfg:{},main:{scrollTop:0},cameraFocus:-1,calendarGeneration:0,calendarLoaded:false,stopPC(){stops++;},closePicker(){},render(){},focusFirst(){},C:Core};vm.createContext(ctx);vm.runInContext(part,ctx);
 ctx.show('home');ctx.show('house');ctx.show('settings');ctx.selectTab('ha');ctx.selectTab('pc');assert.equal(stops,0);
});
