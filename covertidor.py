"""
Convertidor de moneda simple y compatible con PEP8.

Permite dos modos:
- Modo local: el usuario introduce la tasa manualmente o usa --rate.
- Modo live: obtiene la tasa actual desde exchangerate.host usando --live.

Ejemplo de uso:
    python convertidor_moneda.py --from USD --to EUR --amount 100 --live
"""

from __future__ import annotations

import argparse
import sys
from typing import Optional

try:
    import requests
except Exception:  # dependencia opcional
    requests = None


def fetch_rate(base: str, target: str) -> Optional[float]:
    """
    Obtiene la tasa de cambio desde exchangerate.host.

    Devuelve None si falla la petición o si 'requests' no está disponible.
    """
    if requests is None:
        return None

    url = (
        "https://api.exchangerate.host/latest?"
        f"base={base.upper()}&symbols={target.upper()}"
    )

    try:
        response = requests.get(url, timeout=8)
        response.raise_for_status()
        data = response.json()
        rate = data.get("rates", {}).get(target.upper())
        return float(rate) if rate is not None else None
    except Exception:
        return None


def convert_amount(amount: float, rate: float) -> float:
    """Convierte una cantidad usando la tasa proporcionada."""
    return amount * rate


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    """Procesa los argumentos de la línea de comandos."""
    parser = argparse.ArgumentParser(
        prog="convertidor_moneda",
        description="Convertidor de moneda con modo manual y modo en vivo."
    )

    parser.add_argument(
        "--from",
        dest="base",
        required=True,
        help="Moneda origen (ejemplo: USD)"
    )

    parser.add_argument(
        "--to",
        dest="target",
        required=True,
        help="Moneda destino (ejemplo: EUR)"
    )

    parser.add_argument(
        "--amount",
        type=float,
        required=True,
        help="Cantidad a convertir"
    )

    parser.add_argument(
        "--rate",
        type=float,
        default=None,
        help="Tasa manual (si se da, se ignora --live)"
    )

    parser.add_argument(
        "--live",
        action="store_true",
        help="Obtiene la tasa actual desde exchangerate.host"
    )

    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    """Función principal del programa."""
    args = parse_args(argv)

    base = args.base.upper()
    target = args.target.upper()
    amount = args.amount

    # Determinar la tasa
    if args.rate is not None:
        rate = float(args.rate)

    elif args.live:
        rate = fetch_rate(base, target)
        if rate is None:
            print(
                "No fue posible obtener la tasa desde la API. "
                "Verifica tu conexión o instala 'requests'.",
                file=sys.stderr
            )
            return 1
    else:
        try:
            raw = input(f"Ingrese la tasa {base}->{target}: ").strip()
            rate = float(raw)
        except Exception:
            print("Entrada inválida para la tasa.", file=sys.stderr)
            return 1

    # Realizar la conversión
    converted = convert_amount(amount, rate)

    print(
        f"{amount:.2f} {base} = {converted:.2f} {target} "
        f"(tasa usada: {rate:.6f})"
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
