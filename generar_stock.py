"""Genera stock.csv para Gesio (conector «Stock Virtual Nenelandia»).

Entrada: un fichero de texto con una línea por SKU de Amazon FBA: «SKU|disponible».
Salida: stock.csv con cabecera "SKU";"stock", separador punto y coma, saltos CRLF.

Reglas:
- Solo entran los SKU que empiezan por «KSA » y los del mapa MAPA_SKU.
- Stock publicado = max(0, disponible - MARGEN).
- Freno de seguridad: si la entrada trae menos de MIN_FILAS líneas o hay SKU duplicados,
  no se escribe nada y el script termina con error.

Uso: python3 generar_stock.py entrada.txt [salida.csv]
"""
import sys

MARGEN = 5
MIN_FILAS = 150
# SKU de Amazon que no empiezan por «KSA » -> referencia de la ficha FBA en Gesio
MAPA_SKU = {
    "17000": "KSA 17000",
}


def main():
    entrada = sys.argv[1]
    salida = sys.argv[2] if len(sys.argv) > 2 else "stock.csv"
    filas = []
    for linea in open(entrada, encoding="utf-8"):
        linea = linea.strip()
        if not linea:
            continue
        sku, disp = linea.rsplit("|", 1)
        filas.append((sku.strip(), int(disp)))
    if len(filas) < MIN_FILAS:
        sys.exit(f"FRENO: solo {len(filas)} filas (mínimo {MIN_FILAS}); no se publica")
    skus = [s for s, _ in filas]
    dup = sorted({s for s in skus if skus.count(s) > 1})
    if dup:
        sys.exit(f"FRENO: SKU duplicados {dup}; no se publica")
    out = ['"SKU";"stock"']
    for sku, disp in filas:
        ref = MAPA_SKU.get(sku, sku if sku.startswith("KSA ") else None)
        if ref is None:
            continue
        out.append(f'"{ref}";{max(0, disp - MARGEN)}')
    with open(salida, "w", encoding="utf-8", newline="") as f:
        f.write("\r\n".join(out) + "\r\n")
    total = sum(d for _, d in filas)
    print(f"OK {len(out) - 1} referencias en {salida}; {len(filas)} SKU leídos; {total} uds FBA")


if __name__ == "__main__":
    main()
