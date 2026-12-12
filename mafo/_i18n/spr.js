// Calcule les liens épices ↔ recettes à partir des ingrédients en français (spr.json)
const fs=require('fs'),path=require('path'),acorn=require('acorn'),walk=require('acorn-walk'),vm=require('vm');
const html=fs.readFileSync(path.join(__dirname,'..','app','index.html'),'utf8');
const m=/<script>\n(\{[\s\S]*?)<\/script>/.exec(html); const code=m[1];
const ast=acorn.parse(code,{ecmaVersion:'latest'}); const decl={};
walk.simple(ast,{VariableDeclarator(n){if(['SP','RC','RGX'].includes(n.id.name))decl[n.id.name]=code.slice(n.init.start,n.init.end)}});
const ctx={};vm.createContext(ctx);
vm.runInContext(`SP=${decl.SP};RC=${decl.RC};RGX=${decl.RGX};`,ctx);
const out=vm.runInContext(`Object.fromEntries(SP.map(s=>[s.id,RC.filter(r=>s.kw.some(k=>RGX(k).test(r.i.join(' | ')))).map(r=>r.id)]))`,ctx);
fs.writeFileSync(path.join(__dirname,'spr.json'),JSON.stringify(out));
console.log(Object.keys(out).length,'spices', Object.values(out).reduce((a,v)=>a+v.length,0),'links');
