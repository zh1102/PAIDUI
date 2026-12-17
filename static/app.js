(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const STORES = {
    liangzhu: { name:'余杭良渚永旺店', lon:120.058247, lat:30.360548,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1026636351087097&src=8&dpShopIdEncrypt=qB4r17717aa40eb994e267a537935c70620ee8e63d7690a26106e19e772ff72029d4db27vxu5' },
    yinlong: { name:'萧山银隆广场店', lon:120.268275, lat:30.171037,
      url:'https://m.dianping.com/hobbit/9/2KPcCdmJ3Vs' },
    chengbei: { name:'城北万象城店', lon:120.113049, lat:30.351997,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1023221758923918&src=8&dpShopIdEncrypt=qB4r17787aa40cba9de465ab2d905e7a6315fcf47767c1e8741fb88f3072e2293ed3cd6a18b5c0ffe4e66d6b6a691ce2713ffe4d3fd5vxu5' },
    qianwan: { name:'龙湖钱湾天街店', lon:120.380251, lat:30.286651,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1022778862167065&src=8&dpShopIdEncrypt=qB4r17787aa509bf94eb66a125945a736418fcf47464c3e8741fb88f3072e2293ed3cd6a18b5c0ffe4e66d6b6a691ce2713ffe4d3fd5vxu5' },
    erqi: { name:'二七万象城店', lon:113.661854, lat:34.754929,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1241370467&src=8&dpShopIdEncrypt=qB4r177a7ca60dbf9ce766a437935f73630ee8e63d7684a26106e198712bf0252ad6ca691aa1daedb6bc7d73647c5ff6vxu5' },
    zhengdong: { name:'郑东万象城店', lon:113.761862, lat:34.766052,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=852761458&src=8&dpShopIdEncrypt=qB4r1e7d7aa008b998e668b025905d72711afcbe642198e9791ef699752bf6252cd5ca680aafd4aebef7656b716900vxu5' },
    wuhan: { name:'武汉万象城店', lon:114.280583, lat:30.599217,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1873759237&src=8&dpShopIdEncrypt=qB4r17707fa409bd95e163a437935f73610ee8e63d7684a26106e198712bf0252ad6ca691aa1daedb6bc7d73647c5ff6vxu5' },
    luoyang: { name:'西工中州万达店', lon:112.449540, lat:34.674579,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1024083987825180&src=8&dpShopIdEncrypt=qB4r17787aa30eb09fea68a42c9058726a1dfcf47464c2e8741fb88f3072e2293ed3cd6a18b5c0ffe4e66d6b6a691ce2713ffe4d3fd5vxu5' },
    nangang: { name:'南岗红博会展店', lon:126.700128, lat:45.754858,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1028362172250321&src=8&dpShopIdEncrypt=qB4r17787aaf0dbe9ee267a126975d70601cfcf47464c3e8741fb88f3072e2293ed3cd6a18b5c0ffe4e66d6b6a691ce2713ffe4d3fd5vxu5' },
    longwen: { name:'龙文吾悦店', lon:117.688417, lat:24.516790,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1025369071718466&src=8&dpShopIdEncrypt=qB4r17787aa20dbe95e367a223935577641bfcf47464c3e8741fb88f3072e2293ed1c0691bb3c0f9e6f7736b27225fb17132fe07vxu5' },
    xiamen: { name:'厦门万象城店', lon:118.111010, lat:24.472250,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1028783959136255&src=8&dpShopIdEncrypt=qB4r17787aaf09b09fea65aa25915b716718fcf47464c2e8741fb88f3072e2293ed3cd6a18b5c0ffe4e66d6b6a691ce2713ffe4d3fd5vxu5' },
    changqing: { name:'长清大学城商业街店', lon:116.819508, lat:36.556395,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1010328026053892&src=8&dpShopIdEncrypt=qB4r177879a70dba94e362a524975e7b6b1ffcf47464c3e8741fb88f3072e2293ed5cc6c1ab0cffae7e16e6b6a691ce2713ffe4d3fd5vxu5' },
    wuxi: { name:'无锡万象城店', lon:120.279693, lat:31.511699,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1024072439025749&src=8&dpShopIdEncrypt=qB4r17787aa30ebf9ee763aa249058746614fcf47464c3e8741fb88f3072e2293ed5c06910bac0fbe7e1676b6a691ce2713ffe4d3fd5vxu5' },
    chengdu: { name:'成都万象城店', lon:104.115527, lat:30.649556,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1022782919137075&src=8&dpShopIdEncrypt=qB4r17787aa509b09eea61aa25915a736518fcf47464c3e8741fb88f3072e2293ed5ce6a10b6c7fbe2e46f6b6a691ce2713ffe4d3fd5vxu5' },
    haizhou: { name:'海州苏宁店', lon:119.185196, lat:34.598651,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1807910227&src=8&dpShopIdEncrypt=qB4r177078a007b99ce162a437935f73600ee8e63d7684a26106e19c7528f82125d7cf680aafd4aebef7656b716900vxu5' },
    tianyu: { name:'天河天娱广场店', lon:113.339996, lat:23.135703,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1028358169430846&src=8&dpShopIdEncrypt=qB4r17787aaf0dbd94e266aa20915d7b661bfcf47464c3e8741fb88f3072e2293ed4c06e18b4c4ffe5e66b6b6a691ce2713ffe4d3fd5vxu5' },
    tongzhou: { name:'通州万象汇店', lon:116.734717, lat:39.904110,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1023220928578913&src=8&dpShopIdEncrypt=qB4r17787aa40cba9cea62ab2195557a631efcf47464c3e8741fb88f3072e2293ed7cc6e1bb4c5f8efe27d65642a14a96927eb5860vxu5' },
    jinhua: { name:'金华金东万达店', lon:119.676563, lat:29.090858,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1030072306778061&src=8&dpShopIdEncrypt=qB4r17787ba70ebf9ee060a523955573641cfcf47464c2e8741fb88f3072e2293ed3cd6a18b5c0ffe4e66d6b6a691ce2713ffe4d3fd5vxu5' },
    tongcheng: { name:'同成街华联店', lon:116.337566, lat:40.072030,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1030930531263260&src=8&dpShopIdEncrypt=qB4r17787ba707bb9ce663a226945e71641dfcf47464c2e8741fb88f3072e2293ed3cd6a18b5c0ffe4e66d6b6a691ce2713ffe4d3fd5vxu5' },
    // 济南新辰天地使用用户提供的 GCJ-02 坐标，并保留分享链接的本店参数。
    jinanchentian: { name:'历城新辰天地店', lon:117.223525, lat:36.672075,
      url:'https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1276588339&src=8&dpShopIdEncrypt=qB4r177a7fa10bb094e063aa37935f73610ee8e63d7684a26106e19b772ef3222fdecc6f0aafd4aebef7656b716900vxu5' },
    other: { name:'其他门店', lon:120.058247, lat:30.360548, url:'' }
  };
  const DEFAULT = STORES.liangzhu;
  const ee = 0.00669342162296594323, a = 6378245.0;
  const outsideChina = (lon,lat) => lon < 72.004 || lon > 137.8347 || lat < 0.8293 || lat > 55.8271;
  const transformLat = (x,y) => {
    let v=-100+2*x+3*y+0.2*y*y+0.1*x*y+0.2*Math.sqrt(Math.abs(x));
    v+=(20*Math.sin(6*x*Math.PI)+20*Math.sin(2*x*Math.PI))*2/3;
    v+=(20*Math.sin(y*Math.PI)+40*Math.sin(y/3*Math.PI))*2/3;
    return v+(160*Math.sin(y/12*Math.PI)+320*Math.sin(y*Math.PI/30))*2/3;
  };
  const transformLon = (x,y) => {
    let v=300+x+2*y+0.1*x*x+0.1*x*y+0.1*Math.sqrt(Math.abs(x));
    v+=(20*Math.sin(6*x*Math.PI)+20*Math.sin(2*x*Math.PI))*2/3;
    v+=(20*Math.sin(x*Math.PI)+40*Math.sin(x/3*Math.PI))*2/3;
    return v+(150*Math.sin(x/12*Math.PI)+300*Math.sin(x/30*Math.PI))*2/3;
  };
  function wgsToGcj(lon,lat) {
    if (outsideChina(lon,lat)) return [lon,lat];
    let dLat=transformLat(lon-105,lat-35), dLon=transformLon(lon-105,lat-35);
    const r=lat/180*Math.PI, magic=1-ee*Math.sin(r)**2, sqrt=Math.sqrt(magic);
    dLat=dLat*180/((a*(1-ee))/(magic*sqrt)*Math.PI);
    dLon=dLon*180/(a/sqrt*Math.cos(r)*Math.PI);
    return [lon+dLon,lat+dLat];
  }
  function gcjToWgs(lon,lat) {
    if (outsideChina(lon,lat)) return [lon,lat];
    let x=lon,y=lat;
    for (let i=0;i<5;i++) { const z=wgsToGcj(x,y); x+=lon-z[0]; y+=lat-z[1]; }
    return [x,y];
  }

  // 标记只按门店编号关联，避免同名分店相互影响。
  let flags={};
  const dialog=$('flagDialog');
  $('flagCancel').onclick=()=>dialog.close();
  dialog.addEventListener('click',async event=>{
    const state=event.target.dataset.state;
    if (!state || dialog.dataset.busy) return;
    dialog.dataset.busy='1';
    try {
      flags=(await postStoreApi('/api/queue-flag',{id:dialog.dataset.store,state})).flags;
      dialog.close();
      renderStoreSystemList();
    } catch(error){alert(error.message);}
    finally {delete dialog.dataset.busy;}
  });
  const saved = (() => { try { return JSON.parse(localStorage.getItem('queue-map-form-v2')) || {}; } catch { return {}; } })();
  // 自定义门店持久化在后端 SQLite（兼容自动迁移早期浏览器 localStorage 数据）。
  const customKey='queue-map-custom-stores-v1';
  let customStores;
  try { customStores=JSON.parse(localStorage.getItem(customKey) || '{}'); if (!customStores || Array.isArray(customStores) || typeof customStores!=='object') customStores={}; } catch { customStores={}; }
  // 旧数据没有城市字段时，仅从明确出现的直辖市名称推断，否则放入待分类。
  function storeCity(store) {
    if (typeof store.city==='string' && store.city.trim()) return store.city.trim();
    const match=store.name.match(/[（(](北京|上海|天津|重庆)/) || store.name.match(/(北京市|上海市|天津市|重庆市)/);
    return match ? (match[1].endsWith('市') ? match[1] : match[1]+'市') : '待分类';
  }
  function applyServerCustomStores(nextStores) {
    for (const key of Object.keys(STORES)) {
      if (key.startsWith('custom_') && !(key in nextStores)) delete STORES[key];
    }
    customStores = nextStores && typeof nextStores === 'object' ? nextStores : {};
    renderCustomStores();
  }
  async function postStoreApi(endpoint, payload) {
    const response=await fetch(endpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
    const result=await response.json();
    if (!response.ok) throw new Error(result.error || '门店保存失败');
    return result;
  }
  function renderCustomStores() {
    // 重建前保存当前选择，避免刷新数据库后切换到其他门店。
    const previousSelection=$('storeSelect').value;
    $('storeSelect').querySelectorAll('option[data-custom="true"]').forEach(option=>option.remove());
    $('storeSelect').querySelectorAll('optgroup[data-custom-group="true"]').forEach(group=>group.remove());
    for (const [id,store] of Object.entries(customStores)) {
      if (!/^custom_\d+$/.test(id) || !store || typeof store.name!=='string' || (!(store.lon===null && store.lat===null) && (!Number.isFinite(store.lon) || !Number.isFinite(store.lat))) || typeof store.url!=='string') continue;
      STORES[id]=store;
      const city=storeCity(store);
      let group=Array.from($('storeSelect').querySelectorAll('optgroup')).find(g=>g.label===city || (city!=='待分类' && g.label.endsWith(city)));
      if (!group) { group=document.createElement('optgroup'); group.label=city; group.dataset.customGroup='true'; $('storeSelect').insertBefore(group,$('storeSelect').querySelector('option[value="other"]')); }
      const option=document.createElement('option'); option.value=id; option.textContent=store.name; option.dataset.custom='true'; group.appendChild(option);
    }
    if (Array.from($('storeSelect').options).some(option=>option.value===previousSelection)) $('storeSelect').value=previousSelection;
    if (typeof renderStoreSystemList==='function') renderStoreSystemList();
  }
  function shortStoreTitle(text) {
    // 仅缩短明确属于龍歌的名称；其他品牌和数据库原始名称保持不变。
    const clean=text.trim().replace(/^【(.*)】$/, '$1');
    const match=clean.match(/^龍歌自助小火锅\s*(?:·\s*(.+)|[（(](.+)[）)])$/);
    return match ? `龍歌（${match[1] || match[2]}）` : text;
  }
  function createSystemStoreButton(opt, cityTag='') {
    const btn=document.createElement('button');
    btn.type='button';
    btn.className='sys-store-item' + (opt.dataset.custom==='true' ? ' is-custom' : '');
    btn.dataset.value=opt.value;
    btn.title=opt.textContent;
    btn.setAttribute('role','option');
    const main=document.createElement('span'); main.className='sys-item-main';
    const dot=document.createElement('span'); dot.className='sys-item-dot'; dot.setAttribute('aria-hidden','true');
    const name=document.createElement('span'); name.className='sys-item-name'; name.textContent=shortStoreTitle(opt.textContent);
    main.append(dot,name);
    btn.appendChild(main);
    if (cityTag) {
      const tag=document.createElement('span'); tag.className='sys-item-tag'; tag.textContent=cityTag;
      btn.appendChild(tag);
    }
    const check=document.createElement('span');
    check.className='sys-item-check';
    check.setAttribute('aria-hidden','true');
    check.innerHTML='<svg viewBox="0 0 16 16" fill="none"><path d="M3.5 8.5L6.5 11.5L12.5 4.5" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    btn.appendChild(check);
    return btn;
  }
  function syncStoreSystemUI(scrollActive=false) {
    const current=$('storeSelect').value;
    const selectedOption=$('storeSelect').selectedOptions?.[0];
    const parentGroup=selectedOption?.parentElement?.tagName==='OPTGROUP' ? selectedOption.parentElement.label : '';
    if ($('selectedStoreCity')) {
      $('selectedStoreCity').textContent=current==='other' ? '新增门店' : (parentGroup || '门店');
    }
    if ($('selectedStoreName')) {
      $('selectedStoreName').textContent=selectedOption ? selectedOption.textContent : '未选择门店';
    }
    $('storeSystemList')?.querySelectorAll('.sys-store-item').forEach(btn=>{
      const active=btn.dataset.value===current;
      btn.classList.toggle('is-active',active);
      btn.setAttribute('aria-selected',String(active));
      if (active && scrollActive) btn.scrollIntoView({block:'nearest'});
    });
    if ($('quickOtherStore')) {
      const otherActive=current==='other';
      $('quickOtherStore').classList.toggle('is-active',otherActive);
      $('quickOtherStore').setAttribute('aria-pressed',String(otherActive));
    }
  }
  function renderStoreSystemList() {
    const container=$('storeSystemList');
    if (!container) return;
    const query=($('storeSearch')?.value || '').trim().toLowerCase();
    if ($('storeSearchClear')) $('storeSearchClear').hidden=!query;
    container.textContent='';
    let totalCount=0, matchedCount=0;

    // 内置和自存门店按现有城市分组共同展示，数据来源和可编辑权限保持不变。
    const groups=Array.from($('storeSelect').querySelectorAll('optgroup'));
    for (const group of groups) {
      const options=Array.from(group.querySelectorAll('option'));
      totalCount+=options.length;
      const matchesCity=query && group.label.toLowerCase().includes(query);
      const visible=query && !matchesCity ? options.filter(opt=>opt.textContent.toLowerCase().includes(query)) : options;
      if (!visible.length) continue;
      matchedCount+=visible.length;
      const groupEl=document.createElement('div'); groupEl.className='sys-group';
      const header=document.createElement('div'); header.className='sys-group-header';
      const title=document.createElement('span'); title.textContent=group.label;
      const count=document.createElement('span'); count.className='sys-group-count'; count.textContent=String(visible.length);
      header.append(title,count);
      const itemsWrap=document.createElement('div'); itemsWrap.className='sys-group-items';
      // 仅在城市内部将不可排队门店置后，保留原来的搜索与选中行为。
      visible.sort((a,b)=>Number(flags[a.value]==='no')-Number(flags[b.value]==='no'));
      for (const opt of visible) {
        const row=document.createElement('div'), action=document.createElement('button');
        const state=flags[opt.value] || 'unknown';
        row.className='flag-row '+state;
        action.type='button'; action.className='flag-action';
        // 不可排使用紧凑图标，悬停和读屏仍能获取完整含义。
        action.textContent=({yes:'可排',no:'',unknown:'···'})[state];
        action.title=opt.textContent+(state==='no'?' · 不支持在线排队':'')+' · 设置排队状态';
        action.setAttribute('aria-label',action.title);
        action.onclick=()=>{
          dialog.dataset.store=opt.value;
          $('flagTitle').textContent=opt.textContent;
          dialog.querySelectorAll('[data-state]').forEach(b=>b.classList.toggle('chosen',b.dataset.state===state));
          dialog.showModal();
        };
        row.append(createSystemStoreButton(opt,opt.dataset.custom==='true' ? '自存' : ''),action);
        itemsWrap.append(row);
      }
      groupEl.append(header,itemsWrap); container.appendChild(groupEl);
    }

    if (!matchedCount) {
      const empty=document.createElement('div');
      empty.className='sys-empty';
      empty.textContent='没有匹配的门店，请尝试更换城市或关键词，或点击右上角“+ 新增”。';
      container.appendChild(empty);
    }
    if ($('storeCountBadge')) $('storeCountBadge').textContent=`${totalCount} 家`;
    syncStoreSystemUI(false);
  }
  function selectStoreFromSidebar(value) {
    if (!value) return;
    if (typeof currentMode!=='undefined' && currentMode!=='store') setMode('store');
    if ($('storeSelect').value!==value) {
      $('storeSelect').value=value;
      $('storeSelect').dispatchEvent(new Event('change'));
    } else {
      syncStoreSystemUI(false);
    }
  }
  $('storeSystemList')?.addEventListener('click',event=>{
    const item=event.target.closest('.sys-store-item');
    if (item) selectStoreFromSidebar(item.dataset.value);
  });
  $('quickOtherStore')?.addEventListener('click',()=>selectStoreFromSidebar('other'));
  $('storeSearch')?.addEventListener('input',()=>renderStoreSystemList());
  $('storeSearchClear')?.addEventListener('click',()=>{
    $('storeSearch').value='';
    renderStoreSystemList();
    $('storeSearch').focus();
  });
  renderCustomStores();
  let resolvedShopId=null;
  let resolvedCity='';
  const storeUrls = { yinlong:STORES.yinlong.url, liangzhu:STORES.liangzhu.url, chengbei:STORES.chengbei.url, qianwan:STORES.qianwan.url, erqi:STORES.erqi.url,
    zhengdong:STORES.zhengdong.url, wuhan:STORES.wuhan.url, luoyang:STORES.luoyang.url,
    nangang:STORES.nangang.url, longwen:STORES.longwen.url, xiamen:STORES.xiamen.url,
    changqing:STORES.changqing.url, wuxi:STORES.wuxi.url, chengdu:STORES.chengdu.url, haizhou:STORES.haizhou.url,
    tianyu:STORES.tianyu.url, tongzhou:STORES.tongzhou.url, jinhua:STORES.jinhua.url, tongcheng:STORES.tongcheng.url,
    // 保存新门店默认网址，同时保留用户已保存的网址。
    jinanchentian:STORES.jinanchentian.url, other:'', ...(saved.storeUrls || {}) };
  // Migrate the earlier plain link, which showed online queueing as closed.
  const oldLiangzhuUrl='https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1026636351087097';
  if (!storeUrls.liangzhu || storeUrls.liangzhu===oldLiangzhuUrl) storeUrls.liangzhu=STORES.liangzhu.url;
  const oldErqiUrl='https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1241370467';
  const liangzhuToken=new URL(STORES.liangzhu.url).searchParams.get('dpShopIdEncrypt');
  for (const [id,oldUrl] of [['chengbei','https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=1023221758923918'],['erqi',oldErqiUrl],['zhengdong','https://dp.dianping.com/queue-take-order/queue/web/index.html?dpShopId=852761458']]) {
    const current=storeUrls[id];
    if (!current || current===oldUrl || (current.includes(`dpShopId=${new URL(STORES[id].url).searchParams.get('dpShopId')}`) && current.includes(`dpShopIdEncrypt=${liangzhuToken}`))) storeUrls[id]=STORES[id].url;
  }
  const storeId = STORES[saved.store] ? saved.store : 'liangzhu';
  const initial = { ...STORES[storeId], ...saved };
  const needsOtherLocation = (storeId==='other' || storeId.startsWith('custom_')) && saved.locationReady===false;
  $('storeSelect').value = storeId;
  $('queueUrl').value = storeUrls[storeId] || initial.url;
  $('longitude').value = needsOtherLocation ? '' : initial.lon;
  $('latitude').value = needsOtherLocation ? '' : initial.lat;
  const initialWgs = gcjToWgs(Number(initial.lon ?? STORES.other.lon),Number(initial.lat ?? STORES.other.lat));
  const map = L.map('map').setView([initialWgs[1],initialWgs[0]],16);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19, attribution: '&copy; OpenStreetMap contributors'
  }).addTo(map);
  const marker = L.circleMarker([initialWgs[1],initialWgs[0]], {
    radius: 10, color: '#fff', weight: 3, fillColor: '#e96332', fillOpacity: 1
  }).addTo(map);
  const remember = () => {
    storeUrls[$('storeSelect').value] = $('queueUrl').value.trim();
    localStorage.setItem('queue-map-form-v2',JSON.stringify({
      store: $('storeSelect').value, mode: currentMode, storeUrls,
      url: $('queueUrl').value,
      lon: $('longitude').value ? Number($('longitude').value) : STORES.other.lon,
      lat: $('latitude').value ? Number($('latitude').value) : STORES.other.lat,
      locationReady: Boolean($('longitude').value && $('latitude').value)
    }));
  };
  let currentMode = saved.mode === 'scan' ? 'scan' : 'store';
  function setMode(mode) {
    currentMode=mode;
    $('scanPanel').hidden=mode!=='scan';
    $('modeStore').classList.toggle('active',mode==='store');
    $('modeScan').classList.toggle('active',mode==='scan');
    $('modeStore').setAttribute('aria-pressed',String(mode==='store'));
    $('modeScan').setAttribute('aria-pressed',String(mode==='scan'));
    remember();
  }
  $('modeStore').addEventListener('click',()=>setMode('store'));
  $('modeScan').addEventListener('click',()=>setMode('scan'));
  function showStoreMessage() {
    syncStoreSystemUI(false);
    const store=$('storeSelect').value;
    $('deleteSavedStore').hidden=!store.startsWith('custom_');
    $('changeStoreCity').hidden=!store.startsWith('custom_');
    $('sharePanel').hidden=store!=='other';
    if ($('mapGeocodeBar')) $('mapGeocodeBar').hidden=store!=='other';
    $('resetLocation').hidden=store==='other';
    $('storeMessage').classList.toggle('warning',store!=='yinlong');
    $('storeMessage').textContent=store.startsWith('custom_') ? '已保存的自定义门店（存于本地 SQLite 数据库），可在左侧编辑或删除。' : store==='liangzhu'
      ? '已保存良渚永旺店实测成功的取号入口和商场参考坐标。如已有号码，请直接查看进度，不要重复取号。'
      : store==='yinlong'
      ? '已保存萧山银隆广场店的现场二维码网址。商家关闭线上取号时，是否允许通过该入口取号仍由平台判定。'
      : store==='chengbei'
      ? '已保存城北万象城店的本店分享链接参数和商场参考坐标；是否可取号由平台判定。'
      : store==='qianwan'
      ? '已保存杭州龙湖钱湾天街店的本店分享链接参数和商场参考坐标；该点不是 A-3 楼店铺的精确位置，请核对页面门店及取号状态。'
      : store==='erqi'
      ? '已保存郑州二七万象城店的本店分享链接参数和商场参考坐标；是否可取号由平台判定。'
      : store==='zhengdong'
      ? '已保存郑东万象城北区 6 楼 L647 的本店分享链接和参考位置。模拟器页面实测显示可取号；最终是否取号成功以平台页面为准。'
      : store==='wuhan'
      ? '已保存武汉万象城店的本店分享链接参数和商场参考坐标；模拟器实测显示“商家当前可取号”和“立即取号”。该点不是负一楼 FB109 的精确位置，最终取号结果以平台页面为准。'
      : store==='luoyang'
      ? '已保存洛阳西工中州万达店的本店分享链接参数和商场参考坐标。实测：普通入口提示“商家已关闭在线取号”；带 src=8 的入口提示“商家不支持扫码自助取号”，均没有取号按钮。'
      : store==='nangang'
      ? '已保存哈尔滨南岗红博会展店的本店分享链接参数和红博会展购物广场参考坐标；请核对页面门店及取号状态。'
      : store==='longwen'
      ? '已保存漳州龙文吾悦店的本店分享链接参数和吾悦广场参考坐标；请核对页面门店及取号状态。'
      : store==='xiamen'
      ? '已保存厦门万象城店的本店分享链接参数和商场参考坐标；模拟器实测显示“商家当前可取号”和“立即取号”。该点不是二期 NB101 商铺的精确位置，最终取号结果以平台页面为准。'
      // 注明坐标来源，方便用户核对门店位置。
      : store==='jinanchentian'
      ? '已保存济南历城新辰天地店分享链接和用户提供的坐标；请核对门店及取号状态。'
      : store==='changqing'
      ? '已保存济南长清大学城商业街店的本店分享链接参数和紫薇路 2567 号参考坐标；请核对页面门店及取号状态。'
      : store==='wuxi'
      ? '已保存无锡万象城店的本店分享链接参数和万象城西区参考坐标；该点不是负一楼 B130 的精确位置，请核对页面门店及取号状态。'
      : store==='chengdu'
      ? '已保存成都万象城店的本店分享链接参数和万象城 A 馆参考坐标；该点不是 5 楼店铺的精确位置，请核对页面门店及取号状态。'
      : store==='haizhou'
      ? '海州苏宁店的排队页当前显示空白；平台接口返回门店排队信息为空、supportQueue=false。已保存本店分享链接和地图位置，取号前请向门店核实是否开放该入口。'
      : store==='tianyu'
      ? '已保存广州天河天娱广场店的本店分享链接参数和商场参考坐标；该点不是三楼店铺的精确位置，请核对页面门店及取号状态。'
      : store==='jinhua'
      ? '已保存金华金东万达店的本店分享链接和参考坐标。实测平台距离为 8 米；当前提示“餐厅当前暂未排队”，没有取号按钮。是否开放取号以平台当时状态为准。'
      : store==='tongcheng'
      ? '已保存北京同成街华联店的本店分享链接参数及华联同成街商场参考坐标；地址为育知东路 30 号院 5 号楼 B1。尚未实测取号资格，请核对官方页面门店及状态。'
      : store==='tongzhou'
      ? '已保存北京通州万象汇店的本店分享链接参数和首开通州万象汇参考坐标；该点不是五楼店铺的精确位置，请核对页面门店及取号状态。'
      : '首次去其他门店：粘贴完整门店分享文字，识别编号时会尝试自动定位；若未取得坐标，再在地图上选点。';
  }
  $('storeSelect').addEventListener('change',()=>{
    const store=STORES[$('storeSelect').value];
    resolvedShopId=null;
    $('queueUrl').value=$('storeSelect').value.startsWith('custom_') ? store.url : (storeUrls[$('storeSelect').value] || store.url);
    $('qrMessage').textContent='请确认网址属于当前选中的门店。';
    $('qrMessage').classList.remove('error');
    if ($('storeSelect').value==='other' || (store.lon===null && store.lat===null)) {
      $('longitude').value=''; $('latitude').value=''; marker.setStyle({fillColor:'#9aa79d'});
      $('mapMessage').textContent='请在地图上点击这家门店的位置，或输入经纬度。';
      remember();
    } else {
      marker.setStyle({fillColor:'#e96332'}); useGcj(store.lon,store.lat);
    }
    showStoreMessage(); updateStartButton();
  });
  function useGcj(lon,lat,moveMap=true) {
    $('longitude').value=lon.toFixed(6); $('latitude').value=lat.toFixed(6);
    marker.setStyle({fillColor:'#e96332'});
    const [wlon,wlat]=gcjToWgs(lon,lat);
    marker.setLatLng([wlat,wlon]);
    if (moveMap) map.panTo([wlat,wlon]);
    $('mapMessage').classList.remove('error');
    $('mapMessage').textContent=`当前选点：经度 ${lon.toFixed(6)}，纬度 ${lat.toFixed(6)}`;
    // 自定义门店确认选点后保存坐标到后端 SQLite，后续选择时可直接恢复。
    const id=$('storeSelect').value;
    if (id.startsWith('custom_') && customStores[id]) {
      const prev=customStores[id];
      const changed=prev.lon===null || prev.lat===null || Math.abs(prev.lon-lon)>1e-7 || Math.abs(prev.lat-lat)>1e-7;
      if (changed) {
        const updated={...prev,lon,lat};
        customStores={...customStores,[id]:updated};
        STORES[id]=updated;
        postStoreApi('/api/stores/update',{id,lon,lat}).then(res=>{
          if (res.custom_stores) applyServerCustomStores(res.custom_stores);
        }).catch(()=>{ $('mapMessage').textContent+='；坐标同步数据库失败，请稍后重试。'; });
      }
    }
    remember();
    updateStartButton();
  }
  map.on('click',event => {
    const [lon,lat]=wgsToGcj(event.latlng.lng,event.latlng.lat);
    useGcj(lon,lat,false); marker.setLatLng(event.latlng);
  });
  function manualCoordinates() {
    const lon=Number($('longitude').value),lat=Number($('latitude').value);
    if (!$('longitude').value || !$('latitude').value || !Number.isFinite(lon) || !Number.isFinite(lat) || Math.abs(lon)>180 || Math.abs(lat)>90) {
      $('mapMessage').textContent='请输入有效的经度和纬度。'; $('mapMessage').classList.add('error'); return;
    }
    $('mapMessage').classList.remove('error'); useGcj(lon,lat);
  }
  $('longitude').addEventListener('change',manualCoordinates);
  $('latitude').addEventListener('change',manualCoordinates);
  let coordinateTimer;
  for (const id of ['longitude','latitude']) {
    $(id).addEventListener('input',()=>{
      clearTimeout(coordinateTimer);
      coordinateTimer=setTimeout(manualCoordinates,350);
    });
  }
  $('resetLocation').addEventListener('click',()=>{
    if ($('storeSelect').value==='other') return;
    const store=STORES[$('storeSelect').value];
    // 没有已保存坐标时不使用旧位置作为参考点。
    if (store.lon===null || store.lat===null) { $('mapMessage').textContent='该门店尚未保存坐标，请在地图上选点。'; return; }
    useGcj(store.lon,store.lat);
  });
  $('queueUrl').addEventListener('input',()=>{
    remember(); updateStartButton();
  });
  $('copyQueueUrl').addEventListener('click',async()=>{
    const url=$('queueUrl').value.trim();
    if (!url) return;
    try {
      await navigator.clipboard.writeText(url);
      $('queueActionMessage').textContent='网址已复制；定位不会随网址复制。普通浏览器仍使用所在设备的实际位置。';
    } catch {
      $('queueActionMessage').textContent='复制失败，请在上方网址框中手动复制。';
    }
  });
  $('openQueueDirect').addEventListener('click',()=>{
    const url=$('queueUrl').value.trim();
    if (!allowedQueueUrl(url)) return;
    window.open(url,'_blank','noopener,noreferrer');
    $('queueActionMessage').textContent='已尝试在电脑浏览器新标签页打开。这里使用电脑实际位置；如提示距离太远，请用下方模拟器入口。';
  });
  $('shareUrl').addEventListener('input',()=>{
    if ($('storeSelect').value==='other') {
      resolvedShopId=null;
      $('queueUrl').value='';
      $('longitude').value=''; $('latitude').value='';
      marker.setStyle({fillColor:'#9aa79d'});
      $('mapMessage').textContent='识别分享链接后会尝试自动定位；未找到时可手动选点。';
      remember(); updateStartButton();
    }
  });
  $('resolveShare').addEventListener('click',async()=>{
    const share=$('shareUrl').value.trim();
    if (!share) { $('qrMessage').textContent='请先粘贴门店分享链接。'; $('qrMessage').classList.add('error'); return; }
    $('resolveShare').disabled=true;
    $('qrMessage').classList.remove('error'); $('qrMessage').textContent='正在识别门店编号…';
    try {
      const response=await fetch('/api/resolve-store',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({share})});
      const result=await response.json();
      if (!response.ok) throw new Error(result.error || '识别失败');
      resolvedShopId=String(result.shop_id);
      // 只采用地址中明确出现的市名，不根据区县猜城市。
      const cityMatch=(result.address || '').match(/(北京市|上海市|天津市|重庆市|[^省自治区]{2,8}市)/);
      resolvedCity=cityMatch ? cityMatch[1] : '';
      // 将识别到的地址交给用户补充或修正，避免城市缺失导致定位失败。
      $('addressCity').value=resolvedCity; $('addressText').value=result.address || '';
      $('queueUrl').value=result.queue_url; remember(); updateStartButton();
      const entrance=result.onsite_params ? '本店加密参数已用于生成现场入口' : '分享链接没有门店加密参数，已生成普通入口';
      const distanceNote=result.shop_id==='852761458' ? '郑东店会自动使用已验证的位置适配；取号资格以平台页面为准。' : '';
      if (Number.isFinite(Number(result.lon)) && Number.isFinite(Number(result.lat)) && result.lon != null && result.lat != null) {
        useGcj(Number(result.lon),Number(result.lat));
        const source=result.location_source==='saved' ? '已保存的商场参考点' : '高德地址解析结果';
        $('mapMessage').textContent=`地图已定位：${source}，经度 ${Number(result.lon).toFixed(6)}，纬度 ${Number(result.lat).toFixed(6)}。可在地图上微调。`;
        $('qrMessage').textContent=`已识别门店编号 ${result.shop_id}；${entrance}。请核对排队页显示的门店。${distanceNote}`;
      } else {
        $('mapMessage').textContent=result.address
          ? `识别到地址：${result.address}。暂未取得可靠坐标，请在地图上选点或手动填写经纬度。`
          : '分享链接未包含可用地址，请在地图上选点或手动填写经纬度。';
        $('qrMessage').textContent=`已识别门店编号 ${result.shop_id}；${entrance}。地图还需要选点。${distanceNote}`;
      }
    } catch(error) { $('qrMessage').textContent=error.message; $('qrMessage').classList.add('error'); }
    finally { $('resolveShare').disabled=false; }
  });
  // 使用本地服务调用现有高德地址解析，成功后在地图下方给出反馈。
  $('geocodeAddress').addEventListener('click',async()=>{
    const city=$('addressCity').value.trim(), address=$('addressText').value.trim();
    if (!city || !address) { $('mapMessage').textContent='请填写城市和详细地址。'; $('mapMessage').classList.add('error'); return; }
    $('geocodeAddress').disabled=true; $('mapMessage').classList.remove('error'); $('mapMessage').textContent='正在根据地址定位…';
    try {
      const response=await fetch('/api/geocode',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({city,address})});
      const result=await response.json(); if (!response.ok) throw new Error(result.error || '地址定位失败');
      if (!Number.isFinite(result.lon) || !Number.isFinite(result.lat)) throw new Error('返回的坐标无效');
      useGcj(result.lon,result.lat); resolvedCity=city;
      $('mapMessage').textContent=`已根据地址定位：经度 ${result.lon.toFixed(6)}，纬度 ${result.lat.toFixed(6)}，请在地图上核对。`;
    } catch (error) { $('mapMessage').textContent=error.message || '地址定位失败，请手动选点。'; $('mapMessage').classList.add('error'); }
    finally { $('geocodeAddress').disabled=false; }
  });
  // 保存已识别门店到后端 SQLite；没有坐标时保留空值，使用前仍须手动选点。
  $('saveStore').addEventListener('click',async()=>{
    const url=$('queueUrl').value.trim(), lon=Number($('longitude').value), lat=Number($('latitude').value);
    if (!resolvedShopId || !allowedQueueUrl(url) || new URL(url).searchParams.get('dpShopId')!==resolvedShopId) {
      $('qrMessage').textContent='请先重新识别门店，并确认排队网址与门店一致。'; $('qrMessage').classList.add('error'); return;
    }
    // 坐标未识别时允许保存，但有部分或非法输入时必须先纠正。
    const hasLon=Boolean($('longitude').value), hasLat=Boolean($('latitude').value);
    if (hasLon!==hasLat || (hasLon && (!Number.isFinite(lon) || !Number.isFinite(lat) || Math.abs(lon)>180 || Math.abs(lat)>90))) {
      $('qrMessage').textContent='经纬度不完整或无效，请同时填写有效经纬度，或清空后保存。'; $('qrMessage').classList.add('error'); return;
    }
    const id='custom_'+resolvedShopId;
    const name=window.prompt('请输入门店名称，保存前请核对门店和地图位置：', customStores[id]?.name || '');
    if (name===null) return;
    if (!name.trim()) { $('qrMessage').textContent='门店名称不能为空。'; $('qrMessage').classList.add('error'); return; }
    const cityInput=window.prompt('请输入门店所在城市，例如：上海市：', customStores[id]?.city || resolvedCity || (/上海/.test(name) ? '上海市' : ''));
    if (cityInput===null) return;
    const city=cityInput.trim().slice(0,30);
    if (!city) { $('qrMessage').textContent='请输入城市后再保存。'; $('qrMessage').classList.add('error'); return; }
    const payload={id,name:name.trim().slice(0,100),city:city.endsWith('市') ? city : city+'市',url,lon:hasLon ? lon : null,lat:hasLat ? lat : null};
    $('saveStore').disabled=true;
    try {
      const res=await postStoreApi('/api/stores',payload);
      applyServerCustomStores(res.custom_stores);
      storeUrls[id]=res.store.url;
      $('storeSelect').value=id; showStoreMessage(); syncStoreSystemUI(true); remember();
      $('qrMessage').classList.remove('error'); $('qrMessage').textContent=hasLon ? '门店已保存到本地数据库并加入左侧“我保存的门店”。' : '门店已保存；打开排队网页前，请在地图上选点。';
    } catch (error) {
      $('qrMessage').textContent=error.message || '保存失败，请检查本地服务是否运行。'; $('qrMessage').classList.add('error');
    } finally { $('saveStore').disabled=false; }
  });
  // 删除只影响用户保存的条目，不影响内置门店。
  $('deleteSavedStore').addEventListener('click',async()=>{
    const id=$('storeSelect').value;
    if (!id.startsWith('custom_') || !customStores[id] || !window.confirm('确定删除此保存门店？')) return;
    $('deleteSavedStore').disabled=true;
    try {
      const res=await postStoreApi('/api/stores/delete',{id});
      delete STORES[id]; delete storeUrls[id];
      applyServerCustomStores(res.custom_stores);
      $('storeSelect').value='other'; $('storeSelect').dispatchEvent(new Event('change'));
    } catch (error) {
      $('storeMessage').textContent=error.message || '删除失败，请检查本地服务状态。';
    } finally { $('deleteSavedStore').disabled=false; }
  });
  // 允许编辑自存门店的名称和所在城市，不改变其网址和坐标。
  $('changeStoreCity').addEventListener('click',async()=>{
    const id=$('storeSelect').value, store=customStores[id]; if (!store) return;
    const nameInput=window.prompt('请输入门店名称：', store.name || '');
    if (nameInput===null) return;
    const nextName=nameInput.trim().slice(0,100);
    if (!nextName) { $('storeMessage').textContent='门店名称不能为空。'; return; }
    const cityInput=window.prompt('请输入门店所在城市，例如：上海市：',storeCity(store)==='待分类' ? '' : storeCity(store));
    if (cityInput===null) return;
    const nextCity=cityInput.trim().slice(0,30);
    if (!nextCity) { $('storeMessage').textContent='城市不能为空。'; return; }
    $('changeStoreCity').disabled=true;
    try {
      const res=await postStoreApi('/api/stores/update',{id,name:nextName,city:nextCity.endsWith('市') ? nextCity : nextCity+'市'});
      applyServerCustomStores(res.custom_stores);
      $('storeSelect').value=id; showStoreMessage(); syncStoreSystemUI(true); remember();
    } catch (error) {
      $('storeMessage').textContent=error.message || '更新失败，请检查本地服务状态。';
    } finally { $('changeStoreCity').disabled=false; }
  });
  async function syncCustomStoresFromServer() {
    try {
      let legacy=null;
      try {
        const raw=localStorage.getItem(customKey);
        if (raw) {
          const parsed=JSON.parse(raw);
          if (parsed && !Array.isArray(parsed) && typeof parsed==='object' && Object.keys(parsed).length) legacy=parsed;
        }
      } catch {}
      let result;
      if (legacy) {
        result=await postStoreApi('/api/stores/import',{stores:legacy});
        try { localStorage.removeItem(customKey); } catch {}
      } else {
        const response=await fetch('/api/stores');
        if (!response.ok) return;
        result=await response.json();
      }
      // 从 SQLite 恢复标记，兼容旧版门店迁移响应。
      if (!result || !result.custom_stores) return;
      flags=result.flags || (await (await fetch('/api/stores')).json()).flags || {};
      applyServerCustomStores(result.custom_stores);
      if (saved.store && saved.store.startsWith('custom_') && STORES[saved.store] && $('storeSelect').value!==saved.store) {
        $('storeSelect').value=saved.store;
        $('storeSelect').dispatchEvent(new Event('change'));
      } else {
        showStoreMessage();
        syncStoreSystemUI(true);
      }
    } catch {}
  }
  setMode(currentMode); showStoreMessage(); syncStoreSystemUI(true); syncCustomStoresFromServer();
  if (needsOtherLocation) marker.setStyle({fillColor:'#9aa79d'});

  async function decode(blob) {
    $('qrMessage').classList.remove('error'); $('qrMessage').textContent='正在本机识别二维码…';
    try {
      let url='';
      if (typeof jsQR==='function') {
        const bitmap=await createImageBitmap(blob);
        const scale=Math.min(1,2048/Math.max(bitmap.width,bitmap.height));
        const canvas=document.createElement('canvas');
        canvas.width=Math.round(bitmap.width*scale); canvas.height=Math.round(bitmap.height*scale);
        const context=canvas.getContext('2d',{willReadFrequently:true});
        context.drawImage(bitmap,0,0,canvas.width,canvas.height);
        bitmap.close?.();
        const pixels=context.getImageData(0,0,canvas.width,canvas.height);
        const result=jsQR(pixels.data,pixels.width,pixels.height,{inversionAttempts:'attemptBoth'});
        url=result?.data?.trim() || '';
      }
      if (!url && /Mac/i.test(navigator.platform)) {
        const response=await fetch('/api/decode',{method:'POST',body:blob});
        const result=await response.json();
        if (!response.ok) throw new Error(result.error || '识别失败');
        url=result.values.find(value=>/^https:\/\//i.test(value)) || '';
      }
      if (!url) throw new Error('未识别到二维码，请换一张更清晰的照片');
      if (!/^https:\/\//i.test(url)) throw new Error('二维码未包含 HTTPS 网址');
      $('queueUrl').value=url; remember(); updateStartButton();
      $('qrMessage').textContent='已识别网址并填入。';
      return true;
    } catch (error) {
      $('qrMessage').textContent=error.message || '二维码识别失败，请换一张更清晰的照片。'; $('qrMessage').classList.add('error');
      return false;
    }
  }
  $('qrFile').addEventListener('change',async event=>{
    const file=event.target.files?.[0]; if (file) await decode(file);
    event.target.value='';
  });
  let stream=null,timer=null,scanning=false;
  function closeCamera() {
    if (timer) clearInterval(timer); timer=null;
    if (stream) stream.getTracks().forEach(track=>track.stop()); stream=null;
    $('cameraPanel').hidden=true; scanning=false;
  }
  $('cameraClose').addEventListener('click',closeCamera);
  $('cameraButton').addEventListener('click',async()=>{
    try {
      stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'},audio:false});
      $('cameraVideo').srcObject=stream; $('cameraPanel').hidden=false;
      const canvas=document.createElement('canvas');
      timer=setInterval(async()=>{
        const video=$('cameraVideo');
        if (scanning || video.readyState<2) return;
        scanning=true; canvas.width=video.videoWidth; canvas.height=video.videoHeight;
        canvas.getContext('2d').drawImage(video,0,0);
        const blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/png'));
        if (blob && await decode(blob)) closeCamera();
        scanning=false;
      },1200);
    } catch(error) {
      $('qrMessage').textContent='摄像头无法打开。请检查浏览器权限，或上传二维码照片。';
      $('qrMessage').classList.add('error'); closeCamera();
    }
  });

  let latestPhase='idle';
  function allowedQueueUrl(value) {
    try {
      const url=new URL(value);
      return url.protocol==='https:' && ['m.dianping.com','dp.dianping.com','www.dianping.com',
        'h5.dianping.com','i.meituan.com','www.meituan.com'].includes(url.hostname);
    } catch { return false; }
  }
  function validCoordinates() {
    const lon=Number($('longitude').value),lat=Number($('latitude').value);
    return $('longitude').value!=='' && $('latitude').value!=='' && Number.isFinite(lon)
      && Number.isFinite(lat) && Math.abs(lon)<=180 && Math.abs(lat)<=90;
  }
  function updateStartButton() {
    const url=$('queueUrl').value.trim();
    $('queueUrlDisplay').textContent=url || '尚未填写排队网址';
    $('copyQueueUrl').disabled=!url;
    $('openQueueDirect').disabled=!allowedQueueUrl(url);
    $('startButton').disabled=!url || !validCoordinates()
      || latestPhase==='starting' || latestPhase==='connecting';
  }
  async function refreshStatus() {
    try {
      const response=await fetch('/api/status'); const result=await response.json();
      const status=result.status;
      latestPhase=status.phase;
      $('status').textContent=status.message;
      $('status').className='status '+(status.phase==='ready'?'ready':status.phase==='error'?'error':'');
      updateStartButton();
    } catch { $('status').textContent='本地服务未连接。请重新运行 launch.command。'; $('status').className='status error'; }
  }
  $('startButton').addEventListener('click',async()=>{
    manualCoordinates();
    const lon=Number($('longitude').value),lat=Number($('latitude').value);
    if (!$('longitude').value || !$('latitude').value || !Number.isFinite(lon) || !Number.isFinite(lat) || Math.abs(lon)>180 || Math.abs(lat)>90) return;
    const [wgs_lon,wgs_lat]=gcjToWgs(lon,lat);
    const url=$('queueUrl').value.trim();
    if (!url) { $('qrMessage').textContent='请先扫码或输入排队网址。'; $('qrMessage').classList.add('error'); return; }
    if ($('storeSelect').value==='liangzhu' && (url.includes('2KPcCdmJ3Vs') || url.includes('dpShopId=1923018176'))) {
      $('qrMessage').textContent='这是萧山银隆广场店的网址，不能用于良渚永旺店。';
      $('qrMessage').classList.add('error'); return;
    }
    if ($('storeSelect').value==='yinlong' && url.includes('dpShopId=1026636351087097')) {
      $('qrMessage').textContent='这是良渚永旺店的网址，不能用于萧山银隆广场店。';
      $('qrMessage').classList.add('error'); return;
    }
    // 不保存号码，重置前明确提示共享登录态的影响。
    const phone=$('clientPhone').value.trim(),resetLogin=$('resetLogin').checked;
    if(phone && !/^1[3-9][0-9]{9}$/.test(phone)) return alert('请输入有效的 11 位手机号');
    if(phone && !resetLogin) return alert('切换手机号请勾选重置登录');
    if(resetLogin && !confirm('将清除模拟器 Chrome 的美团和点评登录信息，其他标签页可能无法再查看原有排队进度。确认继续？')) return;
    $('startButton').disabled=true;
    try {
      const response=await fetch('/api/start',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({phone,resetLogin,url,lon,lat,wgs_lon,wgs_lat,store:$('storeSelect').value.startsWith('custom_') ? 'other' : $('storeSelect').value})});
      const result=await response.json();
      if (!response.ok) throw new Error(result.error || '启动失败');
      $('clientPhone').value='';
      remember(); await refreshStatus();
    } catch(error) { $('status').textContent=error.message; $('status').className='status error'; $('startButton').disabled=false; }
  });
  refreshStatus(); setInterval(refreshStatus,2500);
})();
