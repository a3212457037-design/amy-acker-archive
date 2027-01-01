 const loading=scope!=='cards'&&bodies(D.art);
 if(loading){
  const count=$('#counts'),ticket=++searchTicket;
  count.textContent=ui('正在载入全文索引…','Loading the full-text index…');
  $('#hits').innerHTML='';$('.pager').innerHTML='';
  loading.then(()=>{if(count.isConnected&&ticket===searchTicket)paint()},()=>{
   if(!count.isConnected||ticket!==searchTicket)return;
   count.innerHTML='<button>'+ui('全文载入失败，点击重试','Could not load full text. Retry')+'</button>';
   count.firstChild.onclick=paint
  });
  return
 }
