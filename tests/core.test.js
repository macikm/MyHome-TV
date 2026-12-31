'use strict';
const assert=require('node:assert/strict');
const C=require('../app/core');
const test=require('node:test');
test('valid settings and default Czech apps',()=>{let c=C.normalize(null);assert.equal(c.apps.length,5);assert.equal(c.inputs.length,3);assert.equal(c.extras[0].id,'com.mytuya.dashboard');assert.equal(c.extras[1].id,'cz.macikm.atariwebos');});
test('URL and ID validation',()=>{assert.equal(C.wsUrl('https://ha.example/'),'wss://ha.example/api/websocket');assert.equal(C.wsUrl('http://192.168.1.1:8123'),'ws://192.168.1.1:8123/api/websocket');for(const u of ['file:///x','https://foo/bar','http://user:pass@foo','https://foo/?a=b'])assert.throws(()=>C.baseUrl(u));assert.equal(C.validId('x;rm'),false);});
test('HA service targets only known domains',()=>{assert.deepEqual(C.serviceFor('light.a','on'),{domain:'light',service:'turn_off',target:{entity_id:'light.a'}});assert.equal(C.serviceFor('light.a','unavailable'),null);assert.equal(C.serviceFor('sensor.a','on'),null);assert.equal(C.serviceFor('scene.a','scening').service,'turn_on');});
test('state formatting and no false on status',()=>{assert.equal(C.display({entity_id:'sensor.a',state:'21.2',attributes:{unit_of_measurement:'°C'}},'temperature').value,'21,2 °C');assert.equal(C.display({entity_id:'climate.x',state:'heat',attributes:{current_temperature:20,target_temperature:22}},'temperature').value,'20 °C');assert.equal(C.display({state:'unavailable'},'toggle').active,false);});
test('directional selection',()=>{const r={x:100,y:100},a=[{x:0,y:100},{x:200,y:100},{x:100,y:200},{x:100,y:0}];assert.equal(C.chooseNeighbor(r,a,'ArrowRight'),1);assert.equal(C.chooseNeighbor(r,a,'ArrowDown'),2);assert.equal(C.chooseNeighbor(r,a,'ArrowUp'),3);});
test('app matching accents, ambiguities',()=>{assert.equal(C.matchApp('ČT iVysílání',[{name:'iVysílání',id:'cz.ct'}]),'cz.ct');assert.equal(C.matchApp('Oneplay',[{title:'Oneplay',id:'a'},{title:'Oneplay',id:'b'}]),'');});
test('Luna launch and errors',async()=>{global.PalmServiceBridge=class{call(uri,json){assert.equal(uri,'luna://com.webos.applicationManager/launch');assert.equal(JSON.parse(json).id,'com.mytuya.dashboard');this.onservicecallback('{"returnValue":true}');}cancel(){}};assert.equal((await C.launch('com.mytuya.dashboard')).returnValue,true);await assert.rejects(C.launch(''));delete global.PalmServiceBridge;});
test('HA auth, request/response, events and disconnect',async()=>{let sent=[];global.WebSocket=class{constructor(){this.readyState=1;}send(s){sent.push(JSON.parse(s));}close(){this.readyState=3;if(this.onclose)this.onclose();}};let ha=new C.HA();ha.connect('http://ha.local:8123','mock');let ws=ha.socket;function msg(v){ws.onmessage({data:JSON.stringify(v)});}msg({type:'auth_required'});assert.deepEqual(sent[0],{type:'auth',access_token:'mock'});msg({type:'auth_ok'});let get=sent.find(x=>x.type==='get_states');let sub=sent.find(x=>x.type==='subscribe_events');msg({type:'result',id:get.id,success:true,result:[{entity_id:'light.a',state:'off',attributes:{}}]});msg({type:'result',id:sub.id,success:true});await Promise.resolve();assert.equal(ha.states['light.a'].state,'off');let action=ha.control('light.a');let req=sent[sent.length-1];assert.equal(req.service,'turn_on');msg({type:'result',id:req.id,success:true});await action;msg({type:'event',event:{data:{entity_id:'light.a',new_state:{entity_id:'light.a',state:'on',attributes:{}}}}});assert.equal(ha.states['light.a'].state,'on');ha.stop();assert.equal(ha.ready,false);delete global.WebSocket;});
test('connection rejects invalid token and stops without retries',()=>{let statuses=[];global.WebSocket=class{constructor(){this.readyState=1;}send(){}close(){this.readyState=3;if(this.onclose)this.onclose();}};let ha=new C.HA({onStatus:s=>statuses.push(s)});ha.connect('https://ha.example','bad');ha.socket.onmessage({data:'{"type":"auth_invalid"}'});assert.equal(ha.ready,false);assert.equal(ha.stopped,true);assert.equal(statuses.at(-1),'error');delete global.WebSocket;});
test('failed service and offline requests cannot report success',async()=>{let ha=new C.HA();await assert.rejects(ha.request({type:'get_states'}),/není připojen/);await assert.rejects(ha.control('light.a'));});
test('0.1.1 migration initializes checked app IDs without overwriting custom values',()=>{
 const old=C.copy(C.defaults);old.apps[0].id='';old.apps[2].id='custom.sky';old.apps[4].id='';old.token='private';let c=C.normalize(old);assert.equal(c.apps[0].id,'voyo.cz');assert.equal(c.apps[2].id,'custom.sky');assert.equal(c.apps[4].id,'ivysilani.tvapp.cz');assert.equal(c.token,'private');
});
test('PC config preserves existing token and permits explicit disconnect; sanitize icons',()=>{
 const c=C.copy(C.defaults);c.haUrl='http://ha.local:8123';c.token='secret';let patch=C.applyPCConfig(c,{weather:'weather.home',token:'',icons:{'ok':'data:image/png;base64,AAAA','bad':'javascript:evil()','svg':'data:image/svg+xml;base64,AAAA'}});
 assert.equal(patch.token,'secret');assert.equal(patch.weather,'weather.home');assert.deepEqual(patch.icons,{ok:'data:image/png;base64,AAAA'});assert.equal(C.applyPCConfig(c,{clearToken:true}).haUrl,'');assert.equal(C.applyPCConfig(c,{clearToken:true}).token,'');assert.throws(()=>C.applyPCConfig(c,{apps:'foo'}));
});
test('PC host validation rejects public or deceptive names',()=>{
 assert.equal(C.pcBaseUrl('http://192.168.1.10:8765'),'http://192.168.1.10:8765');
 for(const url of ['http://192.168.evil.test:8765','http://8.8.8.8','https://192.168.1.1','http://127.0.0.1'])assert.throws(()=>C.pcBaseUrl(url));
});
test('Home Helper list and icon via its own exposed service',async()=>{
 global.PalmServiceBridge=class{call(uri,json){if(uri.endsWith('/listApps')){assert.ok(uri.includes('homehelper.settings.service'));this.onservicecallback(JSON.stringify({returnValue:true,apps:[{id:'voyo.cz',icon:'icon-'+'a'.repeat(40)}]}));}else{assert.ok(uri.endsWith('/icon'));this.onservicecallback('{"returnValue":true,"data":"data:image/png;base64,AAAA"}');}}cancel(){}};
 assert.equal((await C.listApps())[0].id,'voyo.cz');assert.equal(await C.helperIcon('icon-'+'a'.repeat(40)),'data:image/png;base64,AAAA');await assert.rejects(C.helperIcon('../bad'));delete global.PalmServiceBridge;
});
test('PC transport uses simple XHR and surfaces HTTP error without retry',async()=>{
 global.XMLHttpRequest=class{open(method,url){assert.equal(method,'POST');assert.ok(url.endsWith('/tv/pair'));}setRequestHeader(k,v){assert.equal(v,'text/plain;charset=UTF-8');}send(){this.status=403;this.responseText='{"error":"Nesprávný kód."}';this.onload();}};
 await assert.rejects(C.pcRequest('http://10.0.0.50:8765/tv/pair',{code:'12345678'}),/PC HTTP 403.*Nesprávný kód/);delete global.XMLHttpRequest;
});
test('XHR network error falls back to simple Fetch',async()=>{
 global.XMLHttpRequest=class{open(){}setRequestHeader(){}send(){this.status=0;this.onerror();}};
 const old=global.fetch;global.fetch=async (url,opt)=>{assert.equal(opt.headers['Content-Type'],'text/plain;charset=UTF-8');return{status:200,text:async()=>'{"ok":true}'};};try{assert.deepEqual(await C.pcRequest('http://10.0.0.50/tv/pair',{}),{ok:true});}finally{delete global.XMLHttpRequest;global.fetch=old;}
});

test('private profile preserves HA credentials, media and icon settings',()=>{
 const c=C.normalize({haUrl:'https://ha.example.test',token:'secret',weather:'weather.home',apps:[{id:'my.app',name:'A'}],icons:{'my.app':'data:image/png;base64,AAAA'}});
 const p=C.applyProfile(c,{cards:[{name:'Tisk',id:'sensor.print',kind:'printer',powerId:'switch.power',statusId:'sensor.status',timeId:'sensor.remaining'}],roomCards:[{name:'Lamp',id:'light.room',room:'Pracovna',kind:'toggle'}],wasteDate:'sensor.waste',token:'wrong',haUrl:'http://evil.test',apps:[]});
 assert.equal(p.token,'secret');assert.equal(p.haUrl,c.haUrl);assert.equal(p.weather,c.weather);assert.deepEqual(p.apps,c.apps);assert.deepEqual(p.icons,c.icons);
 assert.equal(p.cards[0].powerId,'switch.power');assert.equal(p.roomCards[0].room,'Pracovna');assert.equal(p.wasteDate,'sensor.waste');
 assert.deepEqual(C.roomGroups([{room:'A'},{room:'B'},{room:'A'},{}]),['A','B','Ostatní']);
});
test('printer display: progress and status, no stale percentage with power off or offline',()=>{
 const c={id:'sensor.print',kind:'printer',powerId:'switch.power',statusId:'sensor.status',timeId:'sensor.remaining'};
 const states={'sensor.print':{state:'68',attributes:{}},'switch.power':{state:'on'},'sensor.status':{state:'running',attributes:{}},'sensor.remaining':{state:'12',attributes:{unit_of_measurement:'min'}}};
 assert.equal(C.cardDisplay(c,states,true).value,'68 %');assert.equal(C.cardDisplay(c,states,true).progress,68);
 states['switch.power'].state='off';assert.equal(C.cardDisplay(c,states,true).value,'Vypnuto');assert.equal(C.cardDisplay(c,states,true).progress,undefined);
 states['switch.power'].state='on';states['sensor.print'].state='unavailable';assert.equal(C.cardDisplay(c,states,true).value,'Nedostupné');
 assert.equal(C.cardDisplay(c,states,false).value,'HA offline');
});
test('thermostat tile reports current and target separately',()=>{
 const d=C.cardDisplay({id:'climate.test',kind:'temperature'},{'climate.test':{entity_id:'climate.test',state:'heat',attributes:{current_temperature:21.8,temperature:22}}},true);
 assert.equal(d.value,'21,8 °C');assert.equal(d.sub,'Cíl 22 °C');
});
