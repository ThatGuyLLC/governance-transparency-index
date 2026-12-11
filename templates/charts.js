Chart.defaults.color='rgb(148,163,184)';
Chart.defaults.borderColor='rgba(148,163,184,0.1)';
const latestIdx = DATA.categories[0].scores.length - 1;
new Chart(document.getElementById('radarChart'),{type:'radar',data:{labels:DATA.categories.map(c=>c.short),datasets:[{label:DATA.monthsFull[latestIdx],data:DATA.categories.map(c=>c.scores[latestIdx]),borderColor:'#0891b2',backgroundColor:'rgba(8,145,178,0.15)',pointBackgroundColor:'#0891b2',borderWidth:2}]},options:{responsive:true,plugins:{legend:{display:false}},scales:{r:{beginAtZero:true,max:100,grid:{color:'rgba(148,163,184,0.1)'},angleLines:{color:'rgba(148,163,184,0.1)'},pointLabels:{color:'rgb(148,163,184)',font:{size:12}},ticks:{display:false}}}}});
new Chart(document.getElementById('trendChart'),{type:'line',data:{labels:DATA.months,datasets:[{label:'Index Score',data:DATA.indexScores,borderColor:'#0891b2',backgroundColor:'rgba(8,145,178,0.1)',fill:true,tension:0.3,pointRadius:3,pointBackgroundColor:'#0891b2',borderWidth:2}]},options:{responsive:true,plugins:{legend:{display:false},tooltip:{callbacks:{label:ctx=>ctx.dataset.label+': '+ctx.parsed.y+'%'}}},scales:{y:{min:0,max:100,ticks:{callback:v=>v+'%'}},x:{grid:{display:false},ticks:{maxTicksLimit:12}}}}});
new Chart(document.getElementById('areaChart'),{type:'line',data:{labels:DATA.months,datasets:DATA.categories.map(c=>{return{label:c.short+' ('+Math.round(c.weight*100)+'%)',data:c.scores,borderColor:c.color,backgroundColor:c.color+'18',fill:true,tension:0.3,pointRadius:2,borderWidth:2}})},options:{responsive:true,plugins:{legend:{position:'bottom',labels:{boxWidth:12,padding:16}},tooltip:{callbacks:{label:ctx=>ctx.dataset.label+': '+ctx.parsed.y+'%'}}},scales:{y:{min:0,max:100,ticks:{callback:v=>v+'%'}},x:{grid:{display:false},ticks:{maxTicksLimit:12}}}}});
(function(){
  const container=document.getElementById('sim-sliders'),scoreEl=document.getElementById('sim-score'),latestScores={};
  DATA.categories.forEach(c=>{const v=c.scores[latestIdx];latestScores[c.id]=(v===null||v===undefined)?null:v/100;});
  const sliders={};
  DATA.categories.forEach(c=>{
    const g=document.createElement('div');g.className='sim-slider-group';
    const lbl=document.createElement('label');
    lbl.innerHTML='<span>'+c.short+'</span><span id="sw-'+c.id+'">'+Math.round(c.weight*100)+'%</span>';
    const inp=document.createElement('input');inp.type='range';inp.min=0;inp.max=100;inp.value=Math.round(c.weight*100);
    inp.addEventListener('input',recalc);g.appendChild(lbl);g.appendChild(inp);container.appendChild(g);sliders[c.id]=inp;
  });
  function recalc(){
    let tw=0;DATA.categories.forEach(c=>{if(latestScores[c.id]!==null)tw+=parseInt(sliders[c.id].value);});if(!tw)tw=1;
    let score=0;DATA.categories.forEach(c=>{const ex=latestScores[c.id]===null,w=ex?0:parseInt(sliders[c.id].value)/tw;document.getElementById('sw-'+c.id).textContent=ex?'excluded':Math.round(w*100)+'%';score+=ex?0:latestScores[c.id]*w;});
    scoreEl.textContent=(score*100).toFixed(1);
  }
  if(Object.values(latestScores).some(v=>v===null))recalc();
})();
