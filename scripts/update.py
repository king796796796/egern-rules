"""Convert the public SRS feeds to native Egern rule sets."""
import argparse
import ipaddress
import json
from pathlib import Path
import subprocess
import tempfile
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
RAW = "https://raw.githubusercontent.com/"
BASE = RAW + "king796796796/singbox-srs/main/srs/"
FILES = {
    "lan": "non_ip-lan", "apple_cn": "non_ip-apple_cn",
    "reject-drop": "non_ip-reject-drop", "reject-no-drop": "non_ip-reject-no-drop",
    "reject-nonip": "non_ip-reject", "sogouinput": "non_ip-sogouinput",
    "direct-nonip": "non_ip-direct", "download-domainset": "domainset-download",
    "cdn-nonip": "non_ip-cdn", "telegram-nonip": "non_ip-telegram",
    "global-nonip": "non_ip-global", "domestic-nonip": "non_ip-domestic",
    "reject-ip": "ip-reject", "telegram-ip": "ip-telegram",
    "ios-cn": "ios-cn", "ios-proxy": "ios-proxy",
}
SOURCES = {name: BASE + filename + ".srs" for name, filename in FILES.items()}
SOURCES.update({
    "cn-ip": RAW + "SagerNet/sing-geoip/rule-set/geoip-cn.srs",
    "geosite-cn": RAW + "SagerNet/sing-geosite/rule-set/geosite-cn.srs",
})


def convert(rows):
    groups = {}
    for row in rows:
        if not row:
            raise ValueError("Empty rule")
        for field, values in row.items():
            if field not in {"domain", "domain_suffix", "domain_keyword", "domain_regex", "ip_cidr"}:
                raise ValueError(f"Unsupported field: {field}")
            for value in values if isinstance(values, list) else [values]:
                if not isinstance(value, str) or not value:
                    raise ValueError(f"Invalid value for {field}")
                kind = field
                if field == "domain_suffix" and value.startswith("."):
                    kind, value = "domain_wildcard", "*" + value
                elif field == "ip_cidr":
                    network = ipaddress.ip_network(value, strict=False)
                    kind = "ip_cidr6" if network.version == 6 else "ip_cidr"
                    value = str(network)
                groups.setdefault(kind + "_set", {})[value] = None
    if not groups:
        raise ValueError("Refusing to publish an empty set")
    return groups


def render(groups, no_resolve=False):
    lines = ["no_resolve: true"] if no_resolve else []
    for kind, values in groups.items():
        lines.append(kind + ":")
        lines.extend("  - " + json.dumps(value, ensure_ascii=False) for value in values)
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sing-box", default="sing-box")
    args = parser.parse_args()
    outputs = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, url in SOURCES.items():
            src = Path(tmp) / (name + ".srs")
            with urlopen(url, timeout=45) as response:
                src.write_bytes(response.read())
            dst = src.with_suffix(".json")
            subprocess.run([args.sing_box, "rule-set", "decompile", str(src), "-o", str(dst)], check=True)
            groups = convert(json.loads(dst.read_bytes())["rules"])
            outputs[name] = render(groups, no_resolve=name == "reject-nonip")
            if name == "reject-nonip":
                domains = {k: v for k, v in groups.items() if k.startswith("domain_")}
                if not domains:
                    raise ValueError("Missing DNS rules")
                outputs[name + "-dns"] = render(domains)
    folder = ROOT / "rules"
    folder.mkdir(exist_ok=True)
    for name, content in outputs.items():
        (folder / (name + ".yaml")).write_text(content, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
