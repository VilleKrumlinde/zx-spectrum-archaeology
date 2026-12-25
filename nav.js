// Shared by every game: the row of links at the top of each page.
// A game calls siteNav() with its own pages; the first one is its start page.
function siteNav(pages){
  document.addEventListener('DOMContentLoaded',()=>{
    const here=location.pathname.split('/').pop()||'index.html',n=document.createElement('nav');
    n.setAttribute('aria-label','Pages');
    n.innerHTML='<a href="../index.html">All games</a>'+pages.map(([u,t])=>`<a href="${u}"${u===here?' aria-current="page"':''}>${t}</a>`).join('');
    document.querySelector('main').prepend(n);
  });
}
