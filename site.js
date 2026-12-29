const examples=[
 ['Hindi','hi','namaste','नमस्ते'],['Marathi','mr','namaskar','नमस्कार'],['Nepali','ne','namaste','नमस्ते'],['Sanskrit','sa','namaste','नमस्ते'],['Bengali','bn','nomoskar','নমস্কার'],['Assamese','as','nomoskar','নমস্কাৰ'],['Punjabi','pa','sat sri akal','ਸਤ ਸ੍ਰੀ ਅਕਾਲ'],['Gujarati','gu','namaste','નમસ્તે'],['Odia','or','namaskar','ନମସ୍କାର'],['Tamil','ta','vanakkam','வணக்கம்'],['Telugu','te','namaskaram','నమస్కారం'],['Kannada','kn','namaskara','ನಮಸ್ಕಾರ'],['Malayalam','ml','namaskaram','നമസ്കാരം']
];
const byId=id=>document.getElementById(id);
function activate(button){
 for(const item of button.parentNode.querySelectorAll('button')) item.setAttribute('aria-pressed',String(item===button));
}
for(const [name,lang,roman,native] of examples){
 const button=document.createElement('button');
 button.textContent=name;
 button.setAttribute('aria-pressed',String(lang==='hi'));
 button.onclick=()=>{activate(button);byId('from').textContent=roman;byId('to').lang=lang;byId('to').textContent=native};
 byId('choices').append(button);
}
for(const button of document.querySelectorAll('#tabs button')){
 button.onclick=()=>{activate(button);const a=byId('zoom'),image=a.querySelector('img');image.src=a.href=button.dataset.img+'.png';image.alt='UniLipi '+button.querySelector('b').textContent.slice(2).trim()};
}
byId('share').onclick=async()=>{
 const url=document.querySelector('link[rel=canonical]').href;
 try{if(navigator.share){await navigator.share({title:'UniLipi',text:'Free offline Indic typing for Windows',url});return}}
 catch(e){if(e.name==='AbortError')return}
 try{await navigator.clipboard.writeText(url);byId('note').textContent='Link copied';setTimeout(()=>byId('note').textContent='',2600)}
 catch{prompt('Copy this link',url)}
};
