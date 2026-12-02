const defaults={tasks:[{id:1,title:'تحديد تخصص القناة والجمهور',meta:'استراتيجية · أولوية عالية',done:false},{id:2,title:'إعداد دليل أسلوب المحتوى',meta:'هوية تحريرية',done:false},{id:3,title:'اختبار أول 5 أفكار فيديو',meta:'بحث وتحقق',done:false}],approvals:[{id:1,title:'اعتماد مجال القناة',meta:'قرار تأسيسي · يحتاج موافقتك'}],content:[{id:1,title:'فكرة: حقائق علمية غير متوقعة',meta:'YouTube Shorts · فكرة أولية',status:'مسودة'},{id:2,title:'فكرة: قصص تقنية قصيرة',meta:'YouTube Shorts · فكرة أولية',status:'مسودة'}],revenue:0,expenses:0};
let data;try{data=JSON.parse(localStorage.getItem('abm-data'))||defaults}catch{data=defaults}
const $=id=>document.getElementById(id);const save=()=>{localStorage.setItem('abm-data',JSON.stringify(data));render()};
function render(){
 $('openTasks').textContent=data.tasks.filter(x=>!x.done).length;
 $('contentCount').textContent=data.content.length;
 $('approvalCount').textContent=data.approvals.length;
 $('netProfit').textContent=(data.revenue-data.expenses).toLocaleString('ar-EG')+' ج.م';
 $('revenue').textContent=data.revenue.toLocaleString('ar-EG')+' ج.م';
 $('expenses').textContent=data.expenses.toLocaleString('ar-EG')+' ج.م';
 $('profit').textContent=(data.revenue-data.expenses).toLocaleString('ar-EG')+' ج.م';
 $('taskList').innerHTML=data.tasks.map(t=>`<label class="task"><input type="checkbox" data-task="${t.id}" ${t.done?'checked':''}><span>${escapeHtml(t.title)}<small>${escapeHtml(t.meta)}</small></span></label>`).join('');
 $('approvalList').innerHTML=data.approvals.length?data.approvals.map(a=>`<div class="approval"><div class="details">${escapeHtml(a.title)}<small>${escapeHtml(a.meta)}</small></div><span class="pill amber">بانتظارك</span></div>`).join(''):'<p class="hint">لا توجد موافقات معلقة حالياً.</p>';
 $('contentList').innerHTML=data.content.map(c=>`<div class="content-item"><div class="details">${escapeHtml(c.title)}<small>${escapeHtml(c.meta)}</small></div><span class="status">${escapeHtml(c.status)}</span></div>`).join('');
}
function escapeHtml(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
$('taskList').addEventListener('change',e=>{const id=Number(e.target.dataset.task);const t=data.tasks.find(x=>x.id===id);if(t){t.done=e.target.checked;save()}});
$('addTask').onclick=()=>{const title=prompt('اكتب اسم المهمة:');if(title?.trim()){data.tasks.push({id:Date.now(),title:title.trim(),meta:'مهمة أضافها المدير',done:false});save()}};
$('newIdea').onclick=()=>$('ideaDialog').showModal();
$('ideaForm').addEventListener('submit',e=>{if(e.submitter?.id==='saveIdea'){e.preventDefault();const title=$('ideaTitle').value.trim();if(!title)return;data.content.push({id:Date.now(),title,meta:$('ideaPlatform').value,status:'بانتظار المراجعة'});data.approvals.push({id:Date.now(),title:'مراجعة فكرة: '+title,meta:'موافقة المدير قبل الإنتاج'});$('ideaDialog').close();$('ideaTitle').value='';save()}});
render();
