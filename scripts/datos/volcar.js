// Vuelca a JSON (stdout) las constantes de datos de index.html: node volcar.js index.html
const fs=require('fs');const {equilibrado,literal}=require('./leer.js');
const src=fs.readFileSync(process.argv[2],'utf8');
const ev=l=>Function('return '+l)();
function uno(n){const l=literal(src,n);if(l.length!==1)throw new Error(n+': '+l.length+' coincidencias');return ev(l[0])}
// E, P y B (cristianismo) van en la misma declaración que «const T=[».
function trasT(n){const i=src.indexOf('const T=[');const m=new RegExp('\\]\\],\\s*'+n+'=\\[').exec(src.slice(i));
  if(!m)throw new Error('no '+n);return ev(equilibrado(src,i+m.index+m[0].length-1))}
const out={};for(const n of ['S','F','L','MG','MR','MRC','OH','OT','OP','OS','T'])out[n]=uno(n);
for(const n of ['E','P','B'])out[n]=trasT(n);
process.stdout.write(JSON.stringify(out));
