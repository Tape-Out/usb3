# usb3

USB 3.x SuperSpeed digital link layer over 16-bit PIPE (`gen: [gen1, gen2]`):

- `gen1`：USB 3.0 5 Gbps（8b/10b + 16-bit LFSR 加扰）
- `gen2`：USB 3.1/3.2 10 Gbps（128b/132b + 23-bit LFSR 加扰）

Targets FPGA GTP/GTH PMA transceivers (ICS55 does not provide a SerDes PMA hard macro).

![maturity](https://img.shields.io/badge/maturity-simulated-blue) ![license](https://img.shields.io/badge/license-MIT%20OR%20Apache--2.0%20OR%20MulanPSL--2.0-blue)

Part of the [Tape-Out](https://github.com/Tape-Out) IP library: Bluespec IP over the
bus-neutral contracts in [`hwcore`](https://github.com/Tape-Out/hwcore), assembled by
[`xirang`](https://github.com/Tape-Out/xirang).

## License

任选其一：

- [MIT](LICENSE-MIT)
- [Apache 2.0](LICENSE-APACHE)
- [木兰宽松许可证 第2版](LICENSE-MULAN)

`SPDX-License-Identifier: MIT OR Apache-2.0 OR MulanPSL-2.0`

除非另行说明，你提交的贡献按上述三者同时授权，不附加其他条件。
