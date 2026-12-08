#!/usr/bin/env python3
"""
CLI unificado de Gateways TTS multi-cuenta (ElevenLabs, Cartesia Sonic y Hume AI Octave).

Uso:
  python3 scripts/tts_gateways_cli.py estado
  python3 scripts/tts_gateways_cli.py voces --proveedor cartesia
  python3 scripts/tts_gateways_cli.py voces --proveedor hume
  python3 scripts/tts_gateways_cli.py probar --proveedor cartesia --texto "Hola mundo" --salida /tmp/prueba.mp3
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "video-studio-2d"))

from backend.services.cartesia_gateway import CartesiaGateway
from backend.services.elevenlabs_gateway import ElevenLabsGateway
from backend.services.hume_gateway import HumeGateway


def cmd_estado(args: argparse.Namespace) -> int:
    el = ElevenLabsGateway()
    ca = CartesiaGateway()
    hu = HumeGateway()

    el_status = el.list_accounts_status() if hasattr(el, "list_accounts_status") else {"configured_accounts": len(getattr(el, "_accounts", []))}
    ca_status = ca.list_accounts_status()
    hu_status = hu.list_accounts_status()

    if args.json:
        print(json.dumps({"elevenlabs": el_status, "cartesia": ca_status, "hume": hu_status}, ensure_ascii=False, indent=2))
        return 0

    print("=== ESTADO UNIFICADO DE GATEWAYS TTS (video-studio-2d/backend/.env) ===")
    print(f"  [ElevenLabs] cuentas={el_status.get('configured_accounts', '?')}")
    print(
        f"  [Cartesia]   cuentas={ca_status['configured_accounts']} | listas={ca_status['ready_accounts']} "
        f"| modelo={ca_status['default_model_id']} | voz={ca_status['default_voice_id']}"
    )
    for acc in ca_status["accounts"]:
        print(f"      - {acc['label']} ({acc['masked_key']}) | {acc['status']}")
    print(
        f"  [Hume AI]    cuentas={hu_status['configured_accounts']} | listas={hu_status['ready_accounts']} "
        f"| voz={hu_status['default_voice_id']}"
    )
    for acc in hu_status["accounts"]:
        print(f"      - {acc['label']} ({acc['masked_key']}) | {acc['status']}")
    return 0


def cmd_voces(args: argparse.Namespace) -> int:
    if args.proveedor == "cartesia":
        gw = CartesiaGateway()
        voices = gw.list_voices(language=args.idioma)
        if not voices:
            print("⚠️ No se obtuvieron voces de Cartesia (verifica CARTESIA_API_KEY_1 en video-studio-2d/backend/.env).")
            return 1
        print(f"=== VOCES CARTESIA ({len(voices)} encontradas) ===")
        for v in voices[:30]:
            print(f"  - {v.get('name', '?'):28s} | lang={v.get('language', '?'):4s} | id={v.get('id', '?')}")
        return 0

    gw = HumeGateway()
    voices = gw.list_voices()
    if not voices:
        print("⚠️ No se obtuvieron voces de Hume AI (verifica HUME_API_KEY_1 en video-studio-2d/backend/.env).")
        return 1
    print(f"=== VOCES HUME AI OCTAVE ({len(voices)} encontradas) ===")
    for v in voices[:30]:
        print(f"  - {v.get('name', '?'):32s} | id={v.get('id', '?')}")
    return 0


def cmd_probar(args: argparse.Namespace) -> int:
    out_path = Path(args.salida).expanduser().resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if args.proveedor == "cartesia":
        gw = CartesiaGateway()
        res = gw.synthesize_with_failover(
            text=args.texto,
            voice_id=args.voz,
            model_id=args.modelo,
            language=args.idioma,
        )
    else:
        gw = HumeGateway()
        res = gw.synthesize_with_failover(
            text=args.texto,
            voice_id=args.voz,
            description=args.estilo,
        )
    out_path.write_bytes(res["audio_bytes"])
    print(f"✅ Audio generado vía {res['provider']} ({res['account']}): {out_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="CLI unificado para Gateways TTS (Cartesia, Hume AI y ElevenLabs).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_est = sub.add_parser("estado", help="Muestra estado de cuentas configuradas por empresa")
    p_est.add_argument("--json", action="store_true")
    p_est.set_defaults(func=cmd_estado)

    p_voc = sub.add_parser("voces", help="Lista voces disponibles en Cartesia o Hume AI")
    p_voc.add_argument("--proveedor", choices=["cartesia", "hume"], required=True)
    p_voc.add_argument("--idioma", default="es")
    p_voc.set_defaults(func=cmd_voces)

    p_prb = sub.add_parser("probar", help="Genera un audio de prueba con Cartesia o Hume AI")
    p_prb.add_argument("--proveedor", choices=["cartesia", "hume"], required=True)
    p_prb.add_argument("--texto", required=True)
    p_prb.add_argument("--salida", required=True)
    p_prb.add_argument("--voz", default=None)
    p_prb.add_argument("--modelo", default=None)
    p_prb.add_argument("--idioma", default="es")
    p_prb.add_argument("--estilo", default=None, help="Prompt actoral/emocional para Hume AI Octave")
    p_prb.set_defaults(func=cmd_probar)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
