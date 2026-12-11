# Egern 分流规则

从 16 个公开 SRS 源生成 Egern 原生 YAML 规则集。GitHub Actions 每天 03:23 UTC 检查一次，也支持手动运行。仅在内容变化时提交。转换失败会保留上一版。

公开数据来源为 [singbox-srs](https://github.com/king796796796/singbox-srs)、[sing-geoip](https://github.com/SagerNet/sing-geoip) 和 [sing-geosite](https://github.com/SagerNet/sing-geosite)。每个文件的来源见 [更新脚本](scripts/update.py)。

Egern 的流量规则使用 `rule_set`，DNS 转发使用 `proxy_rule_set`。例如，中国 IP 文件的稳定地址为 [cn-ip.yaml](https://raw.githubusercontent.com/king796796796/egern-rules/main/rules/cn-ip.yaml)。混合拦截集合另外提供仅含域名的 `reject-nonip-dns.yaml`。
