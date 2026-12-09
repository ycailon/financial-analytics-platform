(function(){
  "use strict";
  const buttons=Array.from(document.querySelectorAll("[data-filter]"));
  const cards=Array.from(document.querySelectorAll(".project-card"));
  const search=document.getElementById("project-search");
  const output=document.getElementById("results-line");
  const empty=document.getElementById("empty-state");
  const year=document.getElementById("copyright-year");
  let selected="all";
  function update(){
    const query=(search.value||"").trim().toLocaleLowerCase();
    let shown=0;
    cards.forEach(function(card){
      const matchesCategory=selected==="all"||card.dataset.type===selected;
      const matchesQuery=!query||(card.dataset.search||"").includes(query);
      const visible=matchesCategory&&matchesQuery;
      card.hidden=!visible;
      if(visible)shown++;
    });
    output.textContent="Showing "+shown+" of "+cards.length+" projects";
    empty.hidden=shown!==0;
  }
  buttons.forEach(function(button){
    button.addEventListener("click",function(){
      selected=button.dataset.filter;
      buttons.forEach(function(item){
        const isCurrent=item===button;
        item.classList.toggle("is-active",isCurrent);
        item.setAttribute("aria-pressed",String(isCurrent));
      });
      update();
    });
  });
  search.addEventListener("input",update);
  if(year)year.textContent=String(new Date().getFullYear());
  update();
})();
