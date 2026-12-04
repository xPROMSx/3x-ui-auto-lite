# License Scope and Third-Party Notices

## License Scope

Copyright (C) 2026 xPROMSx contributors.

Additional attribution terms under section 7 of GNU GPL version 3 apply to material added by xPROMSx contributors; see [docs/NOTICE.md](docs/NOTICE.md).

Original code, documentation, and modifications authored by xPROMSx contributors are offered under [GNU GPL-3.0-only](LICENSE). This grant applies only to material and rights those contributors can license. It does not automatically relicense inherited or third-party material or establish GPL licensing for the repository as a whole.

The project builds upon earlier work. Previous authors retain their copyrights and applicable licensing terms. LITE was imported as an independent snapshot of [3X-UI AUTO NGINX](https://github.com/xPROMSx/3x-ui-auto-nginx/tree/cf104de4e2828329e44e88bf859b9ddfe2d99fd6), without the earlier Git history. The upstream history remains a provenance reference. Inclusion in this repository does not imply a transfer of third-party rights. Where permissions for inherited material have not been established, this notice does not imply that such permissions exist. Lineage: [GFW4Fun/x-ui-pro](https://github.com/GFW4Fun/x-ui-pro), then the fork [mozaroc/x-ui-pro](https://github.com/mozaroc/x-ui-pro), then [mozaroc/3x-ui-pro](https://github.com/mozaroc/3x-ui-pro), then 3X-UI AUTO NGINX, then 3X-UI AUTO LITE, now [XRAY AUTO LITE](https://github.com/xPROMSx/Xray-Auto-Lite).

## Third-Party Components

### LibreSpeed

The inherited snapshot's `assets/diagnostics/librespeed/speedtest.js` and `speedtest_worker.js` components originate from [LibreSpeed](https://github.com/librespeed/speedtest), by Federico Dossena. Their existing headers identify GNU LGPLv3. These files are no longer in the active LITE tree; the historical files retain that license and attribution; see [LGPLv3](LICENSES/LGPL-3.0.txt) and the accompanying [GPLv3](LICENSE) license texts.

### Client export design references

The client export generator supplied for LITE was developed using the client profile approaches in [Shark-vil/xray_easy_install_script](https://github.com/Shark-vil/xray_easy_install_script/tree/7cf2252e80b8ce93a62e1036993fa04ea937c539/pyengine) (Apache-2.0) and [MHSanaei/3x-ui](https://github.com/MHSanaei/3x-ui/tree/0ed4e0355cf1fe94a396d60cb637745a2ded28ec/internal/sub) (GPL-3.0). The static Nginx subscription design also references [mack-a/v2ray-agent](https://github.com/mack-a/v2ray-agent/tree/7a06ac78e8ec251a12462c4ba841df25f0adce33) (AGPL-3.0); no v2ray-agent code was copied. The hosted integration test obtains [Mihomo](https://github.com/MetaCubeX/mihomo) separately; it retains its upstream license.

### Separately Obtained Software

The installer downloads [Loyalsoldier/v2ray-rules-dat](https://github.com/Loyalsoldier/v2ray-rules-dat) geodata separately from its published releases. The upstream repository is distributed under GPLv3; its databases and upstream notices are not included in this repository.

The inherited snapshot obtains the official [3x-ui](https://github.com/MHSanaei/3x-ui) panel separately and retains its GNU GPLv3 license. Other separately obtained software, including Xray, nginx, AdGuard Home, Certbot and system packages, retains its respective upstream licenses. None is relicensed by xPROMSx through this repository. The approved target removes the panel and obtains Xray-core directly; inherited source notices remain applicable.
