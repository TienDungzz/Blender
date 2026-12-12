export const categoryNames = {characters:'Nhân vật',basemeshes:'Cơ thể nền',clothing:'Trang phục',collections:'Bộ tài nguyên',references:'Tham khảo',unclassified:'Chưa phân loại'};
export function normalizeSearch(value) { return value.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d').replace(/Đ/g,'D').toLowerCase(); }
export function filterEntries(entries, {query='',category='',source='',state='',sort='default'}={}) {
  const words=normalizeSearch(query).trim().split(/\s+/).filter(Boolean);
  const result=entries.filter(entry => {
    const text=normalizeSearch([entry.name,entry.filename,categoryNames[entry.category] || entry.category].join(' '));
    return words.every(word=>text.includes(word)) && (!category || entry.category===category) && (!source || entry.source===source)
      && (!state || (state==='animated' ? entry.animated : state==='rigged' ? entry.rigged : !entry.animated));
  });
  if(sort==='name') result.sort((a,b)=>a.name.localeCompare(b.name,'vi'));
  if(sort==='small') result.sort((a,b)=>(a.bytes ?? Infinity)-(b.bytes ?? Infinity));
  if(sort==='large') result.sort((a,b)=>(b.bytes ?? -1)-(a.bytes ?? -1));
  return result;
}
