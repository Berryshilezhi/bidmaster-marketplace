const fs=require('node:fs'), path=require('node:path'), vm=require('node:vm'), assert=require('node:assert/strict');
const src=path.resolve(__dirname,'../plugins/bidmaster/skills');
const read=f=>fs.readFileSync(path.join(src,f),'utf8');
const html=read('bidmaster-workbench/assets/workbench.html');
const ids=new Set([...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]));
const js=html.split('<script>')[1].split('</script>')[0];
const key='bidmaster.workbench.v2', old='bidmaster.workbench.v1';
const data={[old]:JSON.stringify({proj:{name:'A',deadline:'2030-01-19'},items:[],checks:{'0-0':true},notes:{'0-0':'示例'}})};
let file,fail=false;
const els={};
function fake(){return {value:'',classList:{add(){},remove(){},toggle(){}},addEventListener(ev,fn){this[ev]=fn},click(){},focus(){}};}
function el(k){assert.ok(ids.has(k),'Missing element: '+k);return els[k]??=fake();}
const ctx={document:{getElementById:el,querySelectorAll:()=>[],addEventListener(){},createElement:fake,body:{appendChild(){}}},window:{addEventListener(){}},localStorage:{getItem:k=>data[k]??null,setItem:(k,v)=>{if(fail)throw Error();data[k]=v}},location:{hash:''},setInterval(){},setTimeout(){},clearTimeout(){},confirm:()=>true,Blob:class{constructor(a){file=a[0]}},URL:{createObjectURL:()=>''},Date:class extends Date{static now(){return new Date('2030-01-19T13:00:00').getTime();}}};
vm.runInNewContext(js,ctx);
const click=k=>el(k).click(), change=(k,v)=>{el(k).value=v;el(k).change()}, book=()=>JSON.parse(data[key]), current=()=>book().projects[book().active], rows=()=>current().items.map(({id,...x})=>x);
function imp(t,append=false){el('importText').value=t;el('importText').input();click(append?'importAppend':'importReplace');}
assert.match(el('countdown').textContent,/补录/);
click('newProject');change('projName','B');assert.deepEqual(current().checks,{});assert.equal(book().projects[0].notes['0-0'],'示例');
change('projDeadline','2030-01-19T13:45');assert.match(el('countdown').textContent,/45 分/);
change('projDeadline','2030-01-19T13:00');assert.equal(el('countdown').textContent,'已截止');
const tmpl=read('tender-analysis/references/output-templates.md').split('## 模板 2')[1];
imp(tmpl.split('```markdown')[1].split('```')[0]);assert.equal(rows().length,2);assert(rows().every(x=>x.req&&x.resp&&x.loc));
imp('| 编号 | 类别 | 招标要求原文摘要 | 原文位置(章节/页码) | 我方响应材料 | 责任人 | 状态 | 风险 |\n|---|---|---|---|---|---|---|---|\n| S-01 | 实质性 | 同工况 | P2 | 检测页 | 技术 | 进行中 | 高 |');assert.equal(rows()[0].resp,'检测页');assert.equal(rows()[0].loc,'P2');
const csv='编号,类别,招标要求原文摘要,原文位置,我方响应材料,责任人,状态,风险\nZ-01,资格,"核对甲|乙,型号\n第二行",附件1,证书,技术,进行中,高';
imp(csv);const one=rows();assert.equal(one[0].req,'核对甲|乙,型号\n第二行');assert.equal(one[0].resp,'证书');
for(const btn of ['btnExportMd','btnExportCsv']){click(btn);imp(file);assert.deepEqual(rows(),one);}
imp(csv,true);assert.deepEqual(rows(),one);imp('编号,要求\nX,');assert.deepEqual(rows(),one);
change('projectSelect','0');assert.equal(current().notes['0-0'],'示例');click('backup');const snapshot=file;
imp(csv);assert.deepEqual(current().notes,{});assert.deepEqual(current().checks,{});
(async()=>{
  const restore=async text=>el('backupFile').change({target:{files:[{text:async()=>text}]}});
  await restore('broken');assert.equal(book().projects.length,2);
  await restore(snapshot);assert.equal(book().projects.length,4);assert.equal(current().notes['0-0'],'示例');assert.equal(book().projects[3].items[0].req,one[0].req);
  fail=true;const prior=data[key];click('btnAdd');el('f_req').value='测试';click('modalSave');assert.match(el('saveStatus').textContent,/未保存/);assert.match(el('toast').textContent,/未保存/);assert.equal(data[key],prior);
  console.log('PASS: migration, isolation, deadline, templates, CSV+Markdown round trips, duplicates, invalid import, reset, backup, restore, failed save');
})().catch(e=>{console.error(e);process.exitCode=1;});
