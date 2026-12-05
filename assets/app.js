const defaults={tasks:[{id:1,title:'تحديد تخصص القناة والجمهور',meta:'استراتيجية · أولوية عالية',done:false},{id:2,title:'إعداد دليل أسلوب المحتوى',meta:'هوية تحريرية',done:false},{id:3,title:'اختبار أول 5 أفكار فيديو',meta:'بحث وتحقق',done:false}],approvals:[{id:1,title:'اعتماد مجال القناة',meta:'قرار تأسيسي · يحتاج موافقتك'}],content:[{id:1,title:'فكرة: حقائق علمية غير متوقعة',meta:'YouTube Shorts · فكرة أولية',status:'مسودة'},{id:2,title:'فكرة: قصص تقنية قصيرة',meta:'YouTube Shorts · فكرة أولية',status:'مسودة'}],videos:[],revenue:0,expenses:0};
let data;try{data=JSON.parse(localStorage.getItem('abm-data'))||defaults}catch{data=defaults}
const agentRoles=[["باحث الاتجاهات","يرتب فرص الموضوعات ويحدد ما يحتاج بيانات حديثة"],["محلل المنافسين","يحلل القنوات والفيديوهات عند توافر مصادر موثوقة"],["محلل YouTube","يتابع المشاهدات والاحتفاظ عند ربط YouTube Analytics"],["مولّد الأفكار","يقترح أفكارًا قابلة للاختبار"],["كاتب السيناريو","يكتب سكربتات إنجليزية أصلية"],["مصمم المشاهد","يجهز أوصاف المشاهد والشخصيات"],["منتج الفيديو","ينسق الصوت والصورة والمونتاج عبر أدوات متصلة"],["مراجع الجودة","يراجع الدقة والأصالة وحقوق الاستخدام"],["محسن العنوان","يقترح العنوان والوصف والصورة المصغرة"],["منسق النشر","يجهز بيانات الرفع ولا ينشر دون موافقتك"],["محلل الأداء","يقيس النتائج بعد توافر بيانات القناة"],["مدير التنسيق","يقسم المهام ويلخص النتائج ويطلب موافقتك"]];
const $=id=>document.getElementById(id);
const save=()=>{localStorage.setItem('abm-data',JSON.stringify(data));render()};
const config=()=>{try{return JSON.parse(localStorage.getItem('abm-settings'))||{workerUrl:''}}catch{return {workerUrl:''}}};
function render(){
 $('agentGrid').innerHTML=agentRoles.map((a,i)=>'<article class="agent-card"><span class="agent-number">'+String(i+1).padStart(2,'0')+'</span><strong>'+escapeHtml(a[0])+'</strong><small>'+escapeHtml(a[1])+'</small><em>دور مُعرّف · غير متصل بمصدر تنفيذ</em></article>').join('');
 $('openTasks').textContent=data.tasks.filter(x=>!x.done).length;
 $('contentCount').textContent=data.content.length;
 $('approvalCount').textContent=data.approvals.length;
 $('netProfit').textContent=(data.revenue-data.expenses).toLocaleString('ar-EG')+' ج.م';
 $('revenue').textContent=data.revenue.toLocaleString('ar-EG')+' ج.م';
 $('expenses').textContent=data.expenses.toLocaleString('ar-EG')+' ج.م';
 $('profit').textContent=(data.revenue-data.expenses).toLocaleString('ar-EG')+' ج.م';
 $('taskList').innerHTML=data.tasks.map(t=>`<label class="task"><input type="checkbox" data-task="${t.id}" ${t.done?'checked':''}><span>${escapeHtml(t.title)}<small>${escapeHtml(t.meta)}</small></span></label>`).join('');
 $('approvalList').innerHTML=data.approvals.length?data.approvals.map(a=>`<div class="approval"><div class="details">${escapeHtml(a.title)}<small>${escapeHtml(a.meta)}</small></div><span class="pill amber">بانتظارك</span></div>`).join(''):'<p class="hint">لا توجد موافقات معلقة حالياً.</p>';
 $('videoList').innerHTML=data.videos?.length?data.videos.map(v=>'<div class="content-item"><div class="details">'+escapeHtml(v.title)+'<small>'+escapeHtml(v.meta)+'</small></div><span class="status">'+escapeHtml(v.status)+'</span></div>').join(''):'<p class="hint">لم يتم حفظ سكريبتات كفيديوهات بعد.</p>';\n $('contentList').innerHTML=data.content.map(c=>`<div class="content-item"><div class="details">${escapeHtml(c.title)}<small>${escapeHtml(c.meta)}</small></div><span class="status">${escapeHtml(c.status)}</span></div>`).join('');
}
function escapeHtml(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
$('taskList').addEventListener('change',e=>{const id=Number(e.target.dataset.task);const t=data.tasks.find(x=>x.id===id);if(t){t.done=e.target.checked;save()}});
$('addTask').onclick=()=>{const title=prompt('اكتب اسم المهمة:');if(title?.trim()){data.tasks.push({id:Date.now(),title:title.trim(),meta:'مهمة أضافها المدير',done:false});save()}};
$('newIdea').onclick=()=>$('ideaDialog').showModal();
$('ideaForm').addEventListener('submit',e=>{if(e.submitter?.id==='saveIdea'){e.preventDefault();const title=$('ideaTitle').value.trim();if(!title)return;data.content.push({id:Date.now(),title,meta:$('ideaPlatform').value,status:'بانتظار المراجعة'});data.approvals.push({id:Date.now(),title:'مراجعة فكرة: '+title,meta:'موافقة المدير قبل الإنتاج'});$('ideaDialog').close();$('ideaTitle').value='';save()}});
const settings=config();$('workerUrl').value=settings.workerUrl||'';
function setStatus(label,ok){$('aiStatus').textContent=label;$('aiStatus').className='pill '+(ok?'green':'amber')}
function buildPrompt(goal,mode){
 const modes={plan:'حلل الفكرة وأنشئ خطة عمل عملية ومراحل ومهام ومؤشرات أداء ومخاطر وتقدير تكاليف بدون اختلاق بيانات.',research:'ضع خطة بحث سوق ومنافسين وكلمات مفتاحية. افصل الحقائق المعروفة عن الفرضيات واذكر ما يحتاج تحققاً بمصادر حديثة.',content:'أنشئ سكربت فيديو عمودي 30-60 ثانية بخطاف قوي ومشاهد وتعليق صوتي ونصوص شاشة ومؤثرات مقترحة وعنوان ووصف. لا تنسخ أعمالاً محمية.',review:'راجع المعلومات المقدمة وحدد ما نجح وما فشل وأسباباً محتملة وخطوات تحسين قابلة للقياس.'};
 return 'أنت المدير التنفيذي المساعد لمشروع رقمي. أجب بالعربية الواضحة وبشكل منظم وقابل للتنفيذ. '+modes[mode]+' قواعد صارمة: لا تدّع أنك نفذت فعلاً أي إجراء خارجي؛ لا تنشر ولا تنفق ولا تشتري ولا تنشئ حسابات؛ اطلب موافقة المدير قبل أي إجراء خارجي؛ لا تختلق أرقاماً أو نتائج أو مصادر. الهدف/الطلب: '+goal;
}
$('saveSettings').onclick=()=>{const workerUrl=$('workerUrl').value.trim().replace(/\/$/,'');localStorage.setItem('abm-settings',JSON.stringify({workerUrl}));setStatus(workerUrl?'تم حفظ الرابط':'غير متصل',false);};
$('assistantForm').addEventListener('submit',async e=>{
 e.preventDefault();const workerUrl=config().workerUrl||$('workerUrl').value.trim().replace(/\/$/,'');const goal=$('userGoal').value.trim();
 $('aiError').hidden=true;$('aiResult').hidden=true;
 if(!workerUrl){$('aiError').textContent='أضف رابط Cloudflare Worker في الإعدادات أولاً، ثم اضغط حفظ الاتصال.';$('aiError').hidden=false;return}
 if(!/^https:\/\//i.test(workerUrl)){$('aiError').textContent='رابط Worker غير صحيح. يجب أن يبدأ بـ https://';$('aiError').hidden=false;return}
 const btn=$('runAssistant');btn.disabled=true;btn.textContent='جاري التحليل…';setStatus('جارٍ الاتصال',false);
 try{
  const response=await fetch(workerUrl,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt:buildPrompt(goal,$('taskMode').value)})});
  const payload=await response.json();if(!response.ok)throw new Error(payload.error||'تعذر الاتصال بمزود الذكاء الاصطناعي');
  if(!payload.text)throw new Error('وصل رد فارغ من المساعد');
  $('aiText').textContent=payload.text;$('aiResult').hidden=false;setStatus('متصل',true);
 }catch(err){$('aiError').textContent='فشل الاتصال: '+err.message+' — تحقق من نشر Worker وإعداد GEMINI_API_KEY والسماح بنطاق GitHub Pages.';$('aiError').hidden=false;setStatus('تعذر الاتصال',false)}
 finally{btn.disabled=false;btn.textContent='حلّل الطلب'}
});
$('copyResult').onclick=async()=>{try{await navigator.clipboard.writeText($('aiText').textContent);$('copyResult').textContent='تم النسخ'}catch{$('copyResult').textContent='تعذر النسخ'}};

async function refreshIntegrations(){
 const box=$('integrationStatus'),note=$('integrationNote'),link=$('youtubeOAuthLink');
 box.innerHTML='<p class="hint">جارٍ فحص Backend…</p>';note.textContent='';
 try{
  const r=await fetch('/api/futuredecoded/health',{cache:'no-store'});
  const s=await r.json();
  const rows=[
   ['Vercel Backend',s.status==='online'?'متصل':'غير متصل',s.status==='online'],
   ['Gemini',s.ai_configured?'مهيأ':'مفقود',s.ai_configured],
   ['رمز حماية الوكيل',s.agent_auth_configured?'مهيأ':'مفقود',s.agent_auth_configured],
   ['YouTube OAuth',s.youtube_oauth_configured?'مكتمل':'يحتاج إعداد بيانات Google OAuth',s.youtube_oauth_configured],
   ['بيانات YouTube العامة',s.youtube_public_data_configured?'مهيأة':'غير مهيأة',s.youtube_public_data_configured],
   ['Higgsfield', 'متصل داخل ChatGPT فقط؛ ليس تكاملاً خادمياً داخل Vercel',false],
   ['رفع YouTube', 'الحساب متصل عبر Windsor؛ يتطلب رابط فيديو عام',false]
  ];
  box.innerHTML=rows.map(([name,value,ok])=>'<div class="task"><span>'+escapeHtml(name)+'<small>'+escapeHtml(value)+'</small></span><span class="pill '+(ok?'green':'amber')+'">'+(ok?'جاهز':'يحتاج عمل')+'</span></div>').join('');
  if(!s.youtube_oauth_client_configured){note.textContent='ربط YouTube OAuth متوقف حتى تُضاف YOUTUBE_CLIENT_ID وYOUTUBE_CLIENT_SECRET في Vercel. لن نعرض رابطًا غير جاهز.';link.hidden=true}
  else if(!s.youtube_oauth_configured){note.textContent='بيانات تطبيق Google موجودة. أكمل موافقة حساب القناة من رابط الربط، ثم احفظ refresh token في Vercel.';link.hidden=false}
  else{note.textContent='YouTube OAuth مكتمل حسب إعدادات Vercel.';link.hidden=false}
 }catch(e){box.innerHTML='<p class="hint">تعذر قراءة حالة Backend: '+escapeHtml(e.message)+'</p>'}
}
$('refreshIntegrations')?.addEventListener('click',refreshIntegrations);
refreshIntegrations();

render();

$('saveScript').onclick=()=>{const text=$('aiText').textContent.trim();if(!text)return;const title=$('userGoal').value.trim().slice(0,75)||'سكريبت جديد';data.videos=data.videos||[];data.videos.unshift({id:Date.now(),title,meta:'YouTube · سكريبت محفوظ من المساعد',status:'سكريبت — ينتظر إنتاج المشاهد والصوت'});data.content.unshift({id:Date.now()+1,title,meta:'YouTube · مسودة سكريبت',status:'محفوظ'});save();$('saveScript').textContent='تم الحفظ كمسودة';};
