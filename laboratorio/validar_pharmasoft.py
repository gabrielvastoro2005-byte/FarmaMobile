"""Pruebas funcionales contra una instancia aislada de PharmaSoft en loopback."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--output", default="resultado-laboratorio.json")
    args = parser.parse_args()
    base = f"http://127.0.0.1:{args.port}/api/v1"
    results = {"fecha": datetime.now().astimezone().isoformat(timespec="seconds"), "base": base}
    def call(method, path, body=None, authorization=None):
        headers = {"Accept":"application/json"}
        if body is not None: headers["Content-Type"]="application/json"
        if authorization is not None: headers["Authorization"]=authorization
        req=Request(base+path, data=None if body is None else json.dumps(body).encode(), headers=headers, method=method)
        try:
            with urlopen(req, timeout=9) as response:
                code,data=response.status,response.read()
        except HTTPError as error:
            code,data=error.code,error.read()
        payload=json.loads(data) if data else {}
        return code,payload
    def item(result):
        code,body=result
        return {"http":code,"mensaje":body.get("message",body.get("mensaje","")) if isinstance(body,dict) else ""}
    tokens={}
    roles={}
    for name,password in (("admin","Admin123"),("vendedor","Vendedor123"),("almacen","Almacen123")):
        code, login = call("POST","/auth/login", {"username":name,"password":password})
        assert code==200,(name,code)
        tokens[name]="Bearer "+login["token"]
        roles[name]={"http_login":code,"permisos":login["permisos"],"vigencia_segundos":login["expiraEnSegundos"]}
    admin=tokens["admin"]
    available=call("GET","/categorias",authorization=admin)[1]
    categories=available.get("contenido",available.get("content",[])) if isinstance(available,dict) else available
    if not categories:
        status,category=call("POST","/categorias",{"nombre":"Insumos de laboratorio","descripcion":"Datos ficticios","estado":True},admin)
        assert status==201,(status,category)
    else: category=categories[0]
    corrida=datetime.now().strftime("%H%M%S%f")
    product={"nombre":"Kit de demostración "+corrida,"precio":12.50,"stock":100,"estado":True,"categoriaId":category["id"]}
    creado=call("POST","/productos",product,admin)
    assert creado[0]==201,creado
    path=f"/productos/{creado[1]['id']}"
    actual=call("PUT",path,{**product,"stock":95},admin)
    detalle=call("GET",path,authorization=admin)
    lista=call("GET","/productos?pagina=0&tamanio=20",authorization=admin)
    cliente=call("POST","/clientes",{"dni":datetime.now().strftime("%H%M%S%f")[:8],"nombres":"Cliente","apellidos":"De Prueba","email":f"demo{creado[1]['id']}@example.test","estado":True},admin)
    assert cliente[0]==201,cliente
    venta={"clienteId":cliente[1]["id"],"detalles":[{"productoId":creado[1]["id"],"cantidad":1}]}
    actions=(("Listar productos","GET","/productos",None),("Registrar producto","POST","/productos",product),("Listar clientes","GET","/clientes",None),("Registrar venta","POST","/ventas",venta),("Ver reportes","GET","/reportes/productos-mas-vendidos",None),("Consultar sesión","GET","/auth/me",None))
    matrix={}
    for label,m,p,body in actions:
        matrix[label]={}
        for role,token in tokens.items():
            content=body
            if label=="Registrar producto":
                content={**product,"nombre":f"Kit de {role} {corrida}"}
            matrix[label][role]=item(call(m,p,content,token))
    tests={
        "Token válido": item(call("GET","/auth/me",authorization=admin)),
        "Token inválido de prueba": item(call("GET","/auth/me",authorization="Bearer token-invalido-de-laboratorio")),
        "Sin cabecera": item(call("GET","/auth/me")),
        "Prefijo en minúscula": item(call("GET","/auth/me",authorization="bearer "+admin[7:])),
        "Permiso insuficiente": item(call("GET","/clientes",authorization=tokens["almacen"])),
    }
    eliminado=call("DELETE",path,authorization=admin)
    # Las ventas pueden impedir eliminar un producto. Se comprueba DELETE con uno de ensayo independiente.
    if eliminado[0] != 204:
        extra=call("POST","/productos",{**product,"nombre":"Producto desechable "+corrida},admin)
        assert extra[0]==201,extra
        path=f"/productos/{extra[1]['id']}"
        eliminado=call("DELETE",path,authorization=admin)
    posborrado=call("GET",path,authorization=admin)
    ausente=call("GET","/productos/2147483647",authorization=admin)
    results.update(roles=roles,matriz=matrix,autorizacion=tests,producto_json=detalle[1],
        crud=dict(listar=item(lista),detalle=item(detalle),crear=item(creado),actualizar=item(actual),eliminar=item(eliminado),ausente=item(ausente),consulta_tras_baja=item(posborrado)))
    Path(args.output).write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf8")
    print(json.dumps({"crud":results["crud"],"autorizacion":tests,"roles":matrix},ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
