document.addEventListener('DOMContentLoaded',()=>{
 const role=document.getElementById('roleSelect'), spec=document.getElementById('specializationField');
 function roleChange(){if(role&&spec)spec.classList.toggle('hidden',role.value!=='advocate')}
 if(role){role.addEventListener('change',roleChange);roleChange()}
 const type=document.getElementById('caseType'), info=document.getElementById('legalInfo');
 function showInfo(){if(!type||!info||!window.caseInfo)return;const d=window.caseInfo[type.value];info.innerHTML=`<h3>${type.value}</h3><p>${d.article}</p><b class="subheading">Potentially relevant laws</b><ul>${d.sections.map(s=>`<li>${s}</li>`).join('')}</ul>`}
 if(type){type.addEventListener('change',showInfo);showInfo()}
 const toggle=document.getElementById('chatToggle'), body=document.getElementById('chatBody'), close=document.getElementById('chatClose');
 if(toggle&&body){toggle.addEventListener('click',()=>{body.classList.toggle('hidden');toggle.querySelector('span').textContent=body.classList.contains('hidden')?'+':'−'});close.addEventListener('click',()=>body.classList.add('hidden'))}
 const form=document.getElementById('chatForm'), input=document.getElementById('chatInput'), messages=document.getElementById('chatMessages');
 if(form){form.addEventListener('submit',async e=>{e.preventDefault();const message=input.value.trim();if(!message)return;addBubble(message,'user');input.value='';try{const res=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message})});const data=await res.json();addBubble(data.reply,'bot')}catch{addBubble('Chat service is unavailable. Please try again.','bot')}})}
 function addBubble(text,who){const b=document.createElement('div');b.className='bubble '+who;b.textContent=text;messages.appendChild(b);messages.scrollTop=messages.scrollHeight}
});
