(()=>{'use strict';
// Mapa do livro e pontes: esconde os separadores de parte durante a busca.
const q=document.getElementById('search');if(!q)return;
const dividers=[...document.querySelectorAll('.part-divider')];
q.addEventListener('input',()=>{const on=q.value.trim()!=='';dividers.forEach(d=>{d.hidden=on;});});
})();
