from pathlib import Path
import re

p = Path("index.html")
s = p.read_text()

def exigir(texto, nombre):
    global s
    if texto not in s:
        raise SystemExit("No encontré: " + nombre + ". No se guardó ningún cambio.")
    s = s.replace(texto, "", 1)

exigir('<div><label>Stock</label><input id="pStock" type="number" min="0" step="0.01" value="0"></div>', "campo stock")
exigir('<th>Stock</th>', "columna stock")
exigir('  stock:Number($("pStock").value||0),\n', "registro de stock")
exigir('<td>${gs(p.precio)} Gs.</td><td>${p.stock} ${esc(p.unidad)}</td>', "stock de la lista")
exigir('<div class="small">${gs(p.precio)} Gs. · Stock: ${p.stock}</div>', "stock de caja")

# Reemplazar edición de productos sin stock
patron = r'window\.editarProducto=async id=>\{.*?\n\};'
nuevo = '''window.editarProducto=async id=>{
 const p=productos.find(x=>String(x.id)===String(id));
 if(!p)return;
 const precio=prompt("Nuevo precio en guaraníes:",p.precio);
 if(precio===null)return;
 if(!Number.isFinite(Number(precio))||Number(precio)<0){
  alert("Ingresá un precio válido.");return;
 }
 const {error}=await db.from("loly_productos")
  .update({precio:Number(precio)}).eq("id",id);
 if(error){alert(error.message);return;}
 await cargarProductos();
};'''
s, n = re.subn(patron, nuevo, s, count=1, flags=re.S)
if n != 1:
    raise SystemExit("No encontré la función de edición. No se guardó ningún cambio.")

# Quitar límites de stock en el carrito
s = re.sub(r'^\s*if\(existente\.cantidad\+1>p\.stock\)\{alert\("Stock insuficiente\."\);return;\}\n', '', s, flags=re.M)
s = re.sub(r'^\s*if\(p\.stock<1\)\{alert\("No hay stock disponible\."\);return;\}\n', '', s, flags=re.M)
s = re.sub(r'^\s*else if\(nueva>original\.stock\)\{alert\("Stock insuficiente\."\);return;\}\n', '', s, flags=re.M)
s = re.sub(r'^\s*const original=productos\.find\(p=>String\(p\.id\)===String\(id\)\);\n', '', s, flags=re.M)

# Quitar descuento automático de stock al cobrar
patron_stock = r'\s*for\(const p of carrito\)\{\s*const \{error:stockError\}=await db\.from\("loly_productos"\)\s*\.update\(\{stock:p\.stock-p\.cantidad\}\)\.eq\("id",p\.id\);\s*if\(stockError\)console\.error\(stockError\);\s*\}'
s, n = re.subn(patron_stock, '', s, count=1)
if n != 1:
    raise SystemExit("No encontré el descuento de stock al cobrar. No se guardó.")

s = s.replace("productos, stock y ventas", "productos, precios y ventas")

# Diseño azul oscuro y verde esmeralda
css = """
/* DISEÑO PROFESIONAL AZUL Y VERDE */
body{background:#101820;color:#edf3f5}
header{background:#172b3a;border-color:#29495a}
header h1,#login h1{color:#35c9a0}
button{background:#159b7b;color:white}
input,select{background:#172630;border-color:#38515e;color:#edf3f5}
label{color:#b6c9d1}
.card{background:#1b2a35;border-color:#304653}
.tabs button{background:#29404e}
.tabs button.active{background:#159b7b}
h2,th{color:#55d6b2}
.total{color:#55d6b2}
.secondary{background:#38566a}
#mensaje{color:#f2ce75}
.producto{border-color:#304653}
.loader{color:#55d6b2}
.spinner{border-color:#38515e;border-top-color:#35c9a0}
#ticket{background:#fff;color:#172b3a;border-color:#b9d7cf}
#ticket h2{color:#159b7b}
body.theme-light{background:#f2f5f6;color:#263640}
body.theme-light header{background:#fff;border-color:#dce5e8}
body.theme-light .card{background:#fff;border-color:#dce5e8}
body.theme-light input,body.theme-light select{background:#fff;color:#263640;border-color:#cbd9de}
body.theme-light .tabs button{background:#dce8e8;color:#29404e}
body.theme-light .tabs button.active{background:#159b7b;color:#fff}
body.theme-light .small,body.theme-light label{color:#607780}
body.theme-light th{color:#159b7b}
body.theme-light .producto{border-color:#dce5e8}
"""
if "@media print{" not in s:
    raise SystemExit("No encontré la sección de impresión. No se guardó.")
s = s.replace("@media print{", css + "\n@media print{", 1)

p.write_text(s)
print("✅ Diseño actualizado y stock eliminado.")
