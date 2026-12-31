"""Browser integration smoke test with simulated TV and HA, no real devices."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1920,'height':1080})
    errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    page.add_init_script("""
    window.calls=[];
    window.PalmServiceBridge=class{
      call(uri,json){window.calls.push({uri,data:JSON.parse(json)});const result=uri.endsWith('listApps')?{returnValue:true,apps:[{id:'voyo.cz',title:'Oneplay'},{id:'com.skyshowtime.tv',title:'SkyShowtime'},{id:'ivysilani.tvapp.cz',title:'iVysílání'}]}:{returnValue:true};setTimeout(()=>this.onservicecallback(JSON.stringify(result)),0);}
      cancel(){}
    };
    window.WebSocket=class{
      constructor(){this.readyState=1;setTimeout(()=>this.emit({type:'auth_required'}),10);}
      emit(m){if(this.onmessage)this.onmessage({data:JSON.stringify(m)});}
      send(raw){const m=JSON.parse(raw);window.calls.push(m);if(m.type==='auth')setTimeout(()=>this.emit({type:'auth_ok'}),10);
      else if(m.type==='get_states')setTimeout(()=>this.emit({type:'result',id:m.id,success:true,result:[{entity_id:'sensor.outside',state:'2.3',attributes:{unit_of_measurement:'°C',friendly_name:'Venkovní teploměr'}},{entity_id:'light.room',state:'off',attributes:{friendly_name:'Lustr'}},{entity_id:'climate.room',state:'heat',attributes:{current_temperature:21,temperature:22,min_temp:5,max_temp:35}}]}),10);
      else if(m.type==='call_service'&&m.domain==='calendar')this.emit({type:'result',id:m.id,success:true,result:{response:{'calendar.test':{events:[{start:'2027-01-03',summary:'Svoz odpadu'}]}}}});
      else {this.emit({type:'result',id:m.id,success:true});if(m.type==='call_service'&&m.domain==='light')this.emit({type:'event',event:{data:{entity_id:'light.room',new_state:{entity_id:'light.room',state:'on',attributes:{friendly_name:'Lustr'}}}}});}}
      close(){this.readyState=3;if(this.onclose)this.onclose();}
    };
    """)
    page.goto((ROOT/'app/index.html').as_uri())
    page.get_by_role('button',name='Oneplay',exact=True).wait_for()
    assert page.evaluate('document.activeElement.textContent')=='Oneplay'
    page.keyboard.press('ArrowRight');assert 'YouTube' in page.evaluate('document.activeElement.textContent')
    page.keyboard.press('Enter');page.wait_for_timeout(50);assert page.evaluate("calls.some(c=>c.data&&c.data.id==='youtube.leanback.v4')")
    page.get_by_role('button',name='Další aplikace').click();page.get_by_role('button',name='MyTuya').click();page.wait_for_timeout(50);assert page.evaluate("calls.some(c=>c.data&&c.data.id==='com.mytuya.dashboard')")
    page.keyboard.press('Escape');page.get_by_role('button',name='Oneplay',exact=True).wait_for()
    page.get_by_role('button',name='Vstupy').click();page.get_by_role('button',name='HDMI 3').click();page.wait_for_timeout(50);assert page.evaluate("calls.some(c=>c.data&&c.data.id==='com.webos.app.hdmi3')")
    page.get_by_role('button',name='Nastavení',exact=False).last.click()
    page.get_by_role('button',name='Načíst aplikace z TV').click();page.wait_for_timeout(100)
    assert page.locator('input').evaluate_all("(els)=>els.some(e=>e.value==='voyo.cz')")
    page.get_by_role('button',name='Home Assistant',exact=True).click()
    page.get_by_label('Základní URL Home Assistantu').fill('http://ha.local:8123')
    page.get_by_label('Dlouhodobý přístupový token').fill('test-token')
    page.get_by_role('button',name='Uložit a připojit').click();page.wait_for_timeout(300)
    assert 'připojeno' in page.locator('#connection').inner_text()
    page.get_by_role('button',name='Entity',exact=True).click()
    page.get_by_label('Venkovní teploměr').fill('sensor.outside')
    page.get_by_label('Entity ID',exact=True).nth(0).fill('climate.room')
    page.get_by_label('Entity ID',exact=True).nth(4).fill('light.room')
    page.get_by_role('button',name='+ Přidat položku').last.click()
    page.get_by_label('Název',exact=True).last.fill('Odpad')
    page.get_by_label('Entity ID',exact=True).last.fill('calendar.test')
    page.get_by_role('button',name='Uložit',exact=True).click()
    page.get_by_role('button',name='Domů',exact=False).last.click()
    assert '2,3 °C' in page.locator('#outside').inner_text()
    assert '21 °C' in page.locator('[data-card="0"]').inner_text()
    page.locator('[data-card="4"]').click();page.wait_for_timeout(250)
    assert 'Zapnuto' in page.locator('[data-card="4"]').inner_text()
    assert page.evaluate("calls.some(c=>c.type==='call_service'&&c.domain==='light'&&c.service==='turn_on')")
    page.locator('[data-card="0"]').click()
    page.get_by_role('button',name='Nastavit teplotu').click();page.wait_for_timeout(100)
    assert page.evaluate("calls.some(c=>c.type==='call_service'&&c.domain==='climate'&&c.service==='set_temperature')")
    page.get_by_role('button',name='Kalendář').click();page.get_by_text('Svoz odpadu',exact=True).wait_for()
    page.get_by_role('button',name='Kamery').click();assert page.locator('.camera-card').count()==4
    page.get_by_role('button',name='Domů',exact=False).last.click()
    page.reload();page.wait_for_timeout(300)
    assert page.evaluate("JSON.parse(localStorage.getItem('myhometv.config.v1')).apps[0].id")== 'voyo.cz'
    assert page.locator('#connection').inner_text().endswith('připojeno')
    assert not errors,errors
    # Preview actual pristine screen without invented HA values.
    fresh=browser.new_page(viewport={'width':1920,'height':1080})
    fresh.goto((ROOT/'app/index.html').as_uri());fresh.wait_for_timeout(150)
    fresh.screenshot(path=str(ROOT.parent/'MyHome-TV-nahled.png'))
    # No vertical scrolling is needed for full default home layout.
    assert fresh.locator('main').evaluate('(m)=>m.scrollHeight<=m.clientHeight+1')
    browser.close()
    print('Browser smoke: navigation, Luna launch, HA auth/state/control/thermostat/calendar, settings and reload OK')
