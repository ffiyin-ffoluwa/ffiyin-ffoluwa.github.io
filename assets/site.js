(function(){var r=document.documentElement,b=document.getElementById('theme');
function show(){b.textContent=r.dataset.theme==='dark'?'\u2600\uFE0F Light':'\uD83C\uDF19 Dark'}
b.onclick=function(){r.dataset.theme=r.dataset.theme==='dark'?'light':'dark';try{localStorage.setItem('theme',r.dataset.theme)}catch(e){}show()};show()})();
