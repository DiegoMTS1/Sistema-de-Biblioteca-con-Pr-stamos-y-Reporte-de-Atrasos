import json
from pathlib import Path

RUTA = Path("biblioteca.json")
PLAZO, MULTA_DIA = 7, 500


def pedir_entero(msg):
    while True:
        try:
            v = int(input(msg))
            if v > 0:
                return v
        except ValueError:
            pass
        print("Ingresa un entero positivo.")


def cargar():
    if not RUTA.exists():
        return {"libros": {}, "prestamos": []}
    try:
        d = json.loads(RUTA.read_text(encoding="utf-8"))
        return {"libros": d.get("libros", {}), "prestamos": d.get("prestamos", [])}
    except Exception:
        return {"libros": {}, "prestamos": []}


def guardar(datos):
    try:
        RUTA.write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")
    except OSError:
        print("Sin disco; copia este JSON:\n" + json.dumps(datos, ensure_ascii=False))


def registrar_libro(datos):
    isbn = input("ISBN: ").strip().upper()
    if not isbn or isbn in datos["libros"]:
        return print("ISBN inválido o repetido.")
    datos["libros"][isbn] = {
        "titulo": input("Título: ").strip(),
        "autor": input("Autor: ").strip(),
        "anio": pedir_entero("Año: "),
        "total": (n := pedir_entero("Copias: ")),
        "disp": n,
    }
    guardar(datos)


def prestar(datos):
    isbn = input("ISBN: ").strip().upper()
    lib = datos["libros"].get(isbn)
    if not lib or lib["disp"] <= 0:
        return print("Libro inexistente o sin copias.")
    socio = input("Socio: ").strip()
    dia = pedir_entero("Día préstamo: ")
    lib["disp"] -= 1
    datos["prestamos"].append({"isbn": isbn, "socio": socio, "dia": dia, "dev": None, "estado": "activo", "multa": 0})
    guardar(datos)


def devolver(datos):
    isbn, socio = input("ISBN: ").strip().upper(), input("Socio: ").strip().lower()
    p = next((x for x in datos["prestamos"] if x["isbn"] == isbn and x["socio"].lower() == socio and x["estado"] == "activo"), None)
    if not p:
        return print("No hay préstamo activo para ese libro y socio.")
    dia = pedir_entero("Día devolución: ")
    if dia < p["dia"]:
        return print("Día menor al préstamo.")
    atraso = max(0, (dia - p["dia"]) - PLAZO)
    p.update({"dev": dia, "estado": "devuelto", "multa": atraso * MULTA_DIA})
    datos["libros"][isbn]["disp"] += 1
    guardar(datos)
    print(f"Devuelto. Atraso: {atraso}d | Multa: {p['multa']}")


def eliminar(datos):
    isbn = input("ISBN: ").strip().upper()
    lib = datos["libros"].get(isbn)
    if not lib:
        return print("No existe.")
    if lib["disp"] < lib["total"] or any(p["isbn"] == isbn and p["estado"] == "activo" for p in datos["prestamos"]):
        return print(f"Bloqueado: hay ejemplares prestados (disp: {lib['disp']}/{lib['total']}).")
    del datos["libros"][isbn]
    guardar(datos)


def reporte(datos):
    conteo = {}
    for p in datos["prestamos"]:
        conteo[p["isbn"]] = conteo.get(p["isbn"], 0) + 1
    print("Más prestados:", sorted(conteo.items(), key=lambda x: x[1], reverse=True))
    print("Sin stock:", [k for k, v in datos["libros"].items() if v["disp"] == 0])
    print("Activos:", [p for p in datos["prestamos"] if p["estado"] == "activo"])


def main():
    datos = cargar()
    ops = {"1": registrar_libro, "2": prestar, "3": devolver, "4": eliminar, "5": reporte}
    while (op := input("\n1:Libro 2:Prestar 3:Devolver 4:Eliminar 5:Reporte 6:Exportar 0:Salir > ").strip()) != "0":
        if op in ops:
            ops[op](datos)
        elif op == "6":
            print(json.dumps(datos, indent=2, ensure_ascii=False))
    guardar(datos)


if __name__ == "__main__":
    main()