// Extrae constantes de datos (literales JS) de index.html sin ejecutar la página.
const fs=require('fs');
// Devuelve el literal equilibrado que empieza en src[i] ('[' o '{'), respetando cadenas.
function equilibrado(src,i){let d=0,q=null,esc=false;
  for(let j=i;j<src.length;j++){const c=src[j];
    if(q){if(esc)esc=false;else if(c==='\\')esc=true;else if(c===q)q=null;continue}
    if(c==="'"||c==='"'||c==='`'){q=c;continue}
    if(c==='['||c==='{')d++;else if(c===']'||c==='}'){d--;if(d===0)return src.slice(i,j+1)}}
  throw new Error('literal sin cerrar en '+i)}
function literal(src,name){const re=new RegExp('(?:const|let) '+name+'=([\\[{])','g');let m,out=[];
  while((m=re.exec(src)))out.push(equilibrado(src,m.index+m[0].length-1));return out}
module.exports={equilibrado,literal};
